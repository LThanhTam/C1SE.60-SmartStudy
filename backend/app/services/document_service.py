import hashlib
import os
import re
import unicodedata
import uuid
from typing import List, Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.course import Course
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.course_service import CourseService
from app.rag.extractor import (
    PageTrackedExtractor,
    EmptyTextLayerError,
    PDFExtractionError,
    SCANNED_OR_EMPTY_PDF_MSG,
)
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import get_embedding_service
from app.rag.vector_store import get_vector_store

ALLOWED_PDF_MIMES = {
    "application/pdf",
    "application/x-pdf",
    "application/acrobat",
    "applications/vnd.pdf",
    "text/pdf",
    "text/x-pdf",
    "application/octet-stream",
}


def sanitize_filename(raw_name: str) -> str:
    """
    Sanitizes uploaded filename to prevent Path Traversal and OS filesystem issues
    while preserving readable Vietnamese/ASCII characters.
    """
    if not raw_name:
        return "document.pdf"
    # Strip any directory components (both POSIX and Windows separators)
    base = os.path.basename(raw_name.replace("\\", "/")).strip()
    base = unicodedata.normalize("NFKC", base)
    # Remove dangerous characters and control bytes
    base = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", base)
    base = base.lstrip(". ")
    if not base.lower().endswith(".pdf"):
        base = f"{base}.pdf"
    stem = base[:-4].strip() or "document"
    stem = re.sub(r"\s+", "_", stem)
    stem = re.sub(r"_+", "_", stem)[:120]
    return f"{stem}.pdf"


class DocumentService:
    @staticmethod
    def _verify_document_manage_permission(db: Session, doc: Document, user: User) -> Course:
        """
        Allows managing (re-index / delete) a document if the user is:
        - ADMIN
        - The LECTURER who owns the course
        - The user (including an enrolled STUDENT) who uploaded this specific document
        """
        course = CourseService.get_course_by_id(db=db, course_id=doc.course_id, user=user)
        role_name = user.role.name if user.role else "STUDENT"
        if role_name == "ADMIN" or course.creator_id == user.id or doc.uploader_id == user.id:
            return course

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn chỉ có quyền xóa hoặc lập chỉ mục lại tài liệu do chính bạn tải lên.",
        )

    @staticmethod
    def _run_ingestion_pipeline(db: Session, doc: Document) -> Document:
        """
        Executes full RAG Ingestion lifecycle:
        PENDING -> PROCESSING -> INDEXED (with page_count & chunk_count) or FAILED (with error_message).
        Uses batched embedding & ChromaDB upserts (32-64 chunks/batch).
        """
        doc.status = DocumentStatus.PROCESSING
        doc.error_message = None
        db.commit()
        db.refresh(doc)

        try:
            # Step A: Page-Tracked Extraction & NFKC Cleaning (enforces >= 50 valid chars)
            pages = PageTrackedExtractor.extract_pages(doc.file_path)
            doc.total_pages = len(pages)

            # Step B: Recursive Page-Aware Chunking (400-800 chars, overlap 50-100 chars)
            chunker = RecursivePageChunker(
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP,
            )
            chunks = chunker.chunk_pages(
                pages=pages,
                course_id=doc.course_id,
                document_id=doc.id,
                doc_name=doc.file_name,
            )
            if not chunks:
                raise EmptyTextLayerError(SCANNED_OR_EMPTY_PDF_MSG)

            # Clean any stale chunks before indexing (idempotent for retry/reindex)
            db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
            vector_store = get_vector_store()
            try:
                vector_store.delete_by_document(document_id=doc.id)
            except Exception:
                pass

            # Step C & D: Batched Embedding Generation + Batched ChromaDB Upsert (32-64 chunks/batch)
            embedder = get_embedding_service()
            batch_size = max(16, min(64, getattr(settings, "EMBEDDING_BATCH_SIZE", 32)))
            vector_ids: List[str] = []

            for start in range(0, len(chunks), batch_size):
                batch_chunks = chunks[start : start + batch_size]
                batch_texts = [c.text for c in batch_chunks]
                try:
                    batch_embeddings = embedder.embed_documents(batch_texts, batch_size=batch_size)
                except TypeError:
                    batch_embeddings = embedder.embed_documents(batch_texts)
                batch_vids = vector_store.add_chunks(
                    chunks=batch_chunks,
                    embeddings=batch_embeddings,
                    batch_size=batch_size,
                )
                vector_ids.extend(batch_vids)

            # Step E: Persist Chunks in Relational DB
            for idx, c in enumerate(chunks):
                db.add(
                    DocumentChunk(
                        document_id=doc.id,
                        course_id=doc.course_id,
                        chunk_index=c.chunk_index,
                        page_number=c.page_number,
                        content=c.text,
                        token_count=c.token_count,
                        vector_id=vector_ids[idx] if idx < len(vector_ids) else None,
                    )
                )

            doc.total_chunks = len(chunks)
            doc.status = DocumentStatus.INDEXED
            doc.error_message = None
            db.commit()
            db.refresh(doc)
            return doc

        except EmptyTextLayerError as e:
            doc.status = DocumentStatus.FAILED
            doc.total_chunks = 0
            doc.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except PDFExtractionError as e:
            doc.status = DocumentStatus.FAILED
            doc.total_chunks = 0
            doc.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except Exception as e:
            doc.status = DocumentStatus.FAILED
            doc.error_message = f"Lỗi lập chỉ mục vector: {str(e)}"
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Lỗi xử lý lập chỉ mục tài liệu: {str(e)}",
            )

    @staticmethod
    def upload_and_ingest_document(
        db: Session,
        course_id: int,
        file: UploadFile,
        title: Optional[str],
        user: User,
    ) -> DocumentResponse:
        # 1. Verify course access (Enrolled Student, Course Lecturer, or Admin)
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

        # 2. Validate extension & MIME type
        orig_raw_name = file.filename or ""
        if not orig_raw_name.lower().strip().endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hệ thống chỉ chấp nhận định dạng tài liệu PDF (.pdf).",
            )

        content_type = (file.content_type or "").lower().strip()
        if content_type and content_type not in ALLOWED_PDF_MIMES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"MIME type '{content_type}' không hợp lệ. Yêu cầu 'application/pdf'.",
            )

        clean_file_name = sanitize_filename(orig_raw_name)

        # 3. Read bytes & validate file size + PDF magic bytes (%PDF-)
        content = file.file.read()
        file_size = len(content)
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File tải lên rỗng (0 byte). Tuyệt đối không thể lưu tài liệu rỗng.",
            )
        if file_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dung lượng file ({file_size / (1024 * 1024):.1f}MB) vượt quá giới hạn tối đa {settings.MAX_UPLOAD_SIZE_MB}MB.",
            )

        # Strict binary signature verification (%PDF- within header bytes)
        if b"%PDF-" not in content[:16]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Định dạng file không hợp lệ: File không có chữ ký nhị phân chuẩn %PDF- (có thể là file khác đổi tên sang .pdf).",
            )

        # 4. Duplicate check via SHA-256 within the same course_id
        file_hash = hashlib.sha256(content).hexdigest()
        existing_doc = db.query(Document).filter(
            Document.course_id == course_id,
            Document.file_hash == file_hash,
        ).first()

        if existing_doc:
            if existing_doc.status == DocumentStatus.INDEXED:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Tài liệu này đã tồn tại trong môn học (trùng nội dung SHA-256 với '{existing_doc.file_name}').",
                )
            # Clean up previous FAILED duplicate record before re-uploading
            if os.path.exists(existing_doc.file_path):
                try:
                    os.remove(existing_doc.file_path)
                except OSError:
                    pass
            db.delete(existing_doc)
            db.commit()

        # 5. Save safely under uploads/course_{course_id}/{uuid}_{filename} with Path Traversal guard
        upload_root = os.path.abspath(settings.UPLOAD_DIR)
        course_dir = os.path.abspath(os.path.join(upload_root, f"course_{course_id}"))
        if os.path.commonpath([upload_root, course_dir]) != upload_root:
            raise HTTPException(status_code=400, detail="Đường dẫn thư mục môn học không hợp lệ.")
        os.makedirs(course_dir, exist_ok=True)

        unique_file_name = f"{uuid.uuid4().hex[:12]}_{clean_file_name}"
        save_path = os.path.abspath(os.path.join(course_dir, unique_file_name))
        if os.path.commonpath([course_dir, save_path]) != course_dir:
            raise HTTPException(status_code=400, detail="Tên file không hợp lệ (phát hiện Path Traversal).")

        with open(save_path, "wb") as f_out:
            f_out.write(content)

        # 6. Create Document in PENDING state first
        doc_title = (title or "").strip() or clean_file_name[:-4].replace("_", " ")
        doc = Document(
            course_id=course_id,
            uploader_id=user.id,
            title=doc_title,
            file_name=clean_file_name,
            file_path=save_path,
            file_size=file_size,
            file_hash=file_hash,
            mime_type="application/pdf",
            status=DocumentStatus.PENDING,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # 7. Run extraction + chunking + batched vector indexing
        doc = DocumentService._run_ingestion_pipeline(db=db, doc=doc)
        return DocumentResponse.model_validate(doc)

    @staticmethod
    def reindex_document(db: Session, document_id: int, user: User) -> DocumentResponse:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        DocumentService._verify_document_manage_permission(db=db, doc=doc, user=user)

        if not doc.file_path or not os.path.exists(doc.file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File PDF gốc không còn tồn tại trên ổ đĩa. Vui lòng xóa bản ghi và tải lên lại.",
            )

        doc = DocumentService._run_ingestion_pipeline(db=db, doc=doc)
        return DocumentResponse.model_validate(doc)

    @staticmethod
    def get_course_documents(db: Session, course_id: int, user: User) -> List[DocumentResponse]:
        # Enforce RBAC course access check (Student must be enrolled!)
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

        docs = (
            db.query(Document)
            .filter(Document.course_id == course_id)
            .order_by(Document.created_at.desc())
            .all()
        )
        return [DocumentResponse.model_validate(d) for d in docs]

    @staticmethod
    def get_document_by_id(db: Session, document_id: int, user: User) -> Document:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        CourseService.get_course_by_id(db=db, course_id=doc.course_id, user=user)
        return doc

    @staticmethod
    def delete_document(db: Session, document_id: int, user: User) -> None:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        DocumentService._verify_document_manage_permission(db=db, doc=doc, user=user)

        # 1. Purge all vector chunks for this document_id from ChromaDB
        try:
            get_vector_store().delete_by_document(document_id=document_id)
        except Exception:
            pass

        # 2. Safely remove physical PDF file on disk (graceful if already deleted)
        if doc.file_path and os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except OSError:
                pass

        # 3. Delete DocumentChunk & Document records in Relational DB
        db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete()
        db.delete(doc)
        db.commit()
