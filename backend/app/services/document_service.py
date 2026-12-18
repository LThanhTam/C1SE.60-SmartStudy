import hashlib
import logging
import os
import re
import unicodedata
import uuid
from typing import List, Optional, Tuple
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.course import Course
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentPageContentResponse
from app.services.course_service import CourseService
from app.services.rag_config_service import RAGConfigService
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

logger = logging.getLogger(__name__)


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
    def _verify_document_manage_permission(db: Session, course_id: int, user: User) -> Course:
        """
        Strict RBAC: Only ADMIN or the LECTURER who owns the course may upload,
        re-index, or delete course PDF materials. Students are strictly forbidden (403).
        """
        course = CourseService.get_course_by_id(db=db, course_id=course_id, user=user)
        role_name = (user.role.name if user.role else "STUDENT").upper()
        if role_name == "ADMIN" or (role_name == "LECTURER" and course.creator_id == user.id):
            return course

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ Giảng viên phụ trách môn học hoặc Quản trị viên mới có quyền quản lý tài liệu PDF.",
        )

    @staticmethod
    def _mark_document_failed(db: Session, doc_id: int, error_message: str) -> None:
        """
        Persist FAILED status cleanly so a document never remains stuck in UPLOADING or PROCESSING.
        If the session is in an invalidated transaction state, roll back before updating.
        """
        try:
            failed_doc = db.query(Document).filter(Document.id == doc_id).first()
            if failed_doc:
                failed_doc.status = DocumentStatus.FAILED
                failed_doc.total_chunks = 0
                failed_doc.error_message = error_message
                db.commit()
        except Exception:
            db.rollback()
            failed_doc = db.query(Document).filter(Document.id == doc_id).first()
            if failed_doc:
                failed_doc.status = DocumentStatus.FAILED
                failed_doc.total_chunks = 0
                failed_doc.error_message = error_message
                db.commit()

    @staticmethod
    def _run_ingestion_pipeline(db: Session, doc: Document) -> Document:
        """
        Executes full RAG Ingestion lifecycle:
        UPLOADING -> PROCESSING -> INDEXED (with page_count & chunk_count) or FAILED (with error_message).
        Uses batched embedding & ChromaDB upserts (32-64 chunks/batch).
        """
        doc_id = doc.id
        doc.status = DocumentStatus.PROCESSING
        doc.error_message = None
        db.commit()
        db.refresh(doc)

        try:
            # Step A: Page-Tracked Extraction & NFKC Cleaning (enforces >= 50 valid chars)
            pages = PageTrackedExtractor.extract_pages(doc.file_path)
            doc.total_pages = len(pages)

            # Step B: Recursive Page-Aware Chunking using persisted Admin RAG Config
            rag_cfg = RAGConfigService.get_config(db)
            chunker = RecursivePageChunker(
                chunk_size=rag_cfg.chunk_size,
                chunk_overlap=rag_cfg.chunk_overlap,
            )
            chunks = chunker.chunk_pages(
                pages=pages,
                course_id=doc.course_id,
                document_id=doc.id,
                doc_name=doc.file_name,
            )
            if not chunks:
                raise EmptyTextLayerError(SCANNED_OR_EMPTY_PDF_MSG)

            # Step C: Compute all embeddings before modifying existing ChromaDB vectors
            embedder = get_embedding_service()
            batch_size = max(16, min(64, getattr(settings, "EMBEDDING_BATCH_SIZE", 32)))
            all_embeddings: List[List[float]] = []

            for start in range(0, len(chunks), batch_size):
                batch_chunks = chunks[start : start + batch_size]
                batch_texts = [c.text for c in batch_chunks]
                try:
                    batch_embeddings = embedder.embed_documents(batch_texts, batch_size=batch_size)
                except TypeError:
                    batch_embeddings = embedder.embed_documents(batch_texts)
                all_embeddings.extend(batch_embeddings)

            # Step D: Clean stale chunks only after embeddings succeed, then upsert in batches
            vector_store = get_vector_store()
            try:
                vector_store.delete_by_document(document_id=doc.id)
            except Exception:
                pass

            vector_ids: List[str] = []
            vectors_upserted = True
            for start in range(0, len(chunks), batch_size):
                batch_chunks = chunks[start : start + batch_size]
                batch_embeddings = all_embeddings[start : start + batch_size]
                batch_vids = vector_store.add_chunks(
                    chunks=batch_chunks,
                    embeddings=batch_embeddings,
                    batch_size=batch_size,
                )
                vector_ids.extend(batch_vids)

            # Step E: Persist Chunks in Relational DB inside a nested savepoint
            with db.begin_nested():
                db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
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
            DocumentService._mark_document_failed(db=db, doc_id=doc_id, error_message=str(e))
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except PDFExtractionError as e:
            DocumentService._mark_document_failed(db=db, doc_id=doc_id, error_message=str(e))
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except Exception as e:
            if locals().get("vectors_upserted"):
                try:
                    get_vector_store().delete_by_document(document_id=doc_id)
                except Exception as cleanup_exc:
                    logger.warning("Failed to rollback ChromaDB vectors for doc %s: %s", doc_id, cleanup_exc)
            DocumentService._mark_document_failed(
                db=db,
                doc_id=doc_id,
                error_message=f"Lỗi lập chỉ mục vector: {str(e)}",
            )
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
        # 1. Enforce strict RBAC (only Course Lecturer or Admin)
        DocumentService._verify_document_manage_permission(db=db, course_id=course_id, user=user)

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

        # 3. Read bytes in chunks & validate file size + PDF magic bytes (%PDF-)
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        buf = bytearray()
        while True:
            piece = file.file.read(65536)
            if not piece:
                break
            buf.extend(piece)
            if len(buf) > max_bytes:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Dung lượng file vượt quá giới hạn tối đa {settings.MAX_UPLOAD_SIZE_MB}MB.",
                )

        content = bytes(buf)
        file_size = len(content)

        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File tải lên rỗng (0 byte). Tuyệt đối không thể lưu tài liệu rỗng.",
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
            if existing_doc.status != DocumentStatus.FAILED:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Tài liệu này đang được xử lý lập chỉ mục. Vui lòng đợi hoàn tất.",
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

        # 6. Create Document in UPLOADING state first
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
            status=DocumentStatus.UPLOADING,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # 7. Run extraction + chunking + batched vector indexing
        doc = DocumentService._run_ingestion_pipeline(db=db, doc=doc)
        return DocumentResponse.model_validate(doc)

    @staticmethod
    def resolve_physical_file_path(doc: Document) -> Optional[str]:
        """Resolve stored PDF path safely, supporting relative paths from backend root."""
        raw_path = (doc.file_path or "").strip()
        if not raw_path:
            return None
        if os.path.exists(raw_path):
            return raw_path
        if not os.path.isabs(raw_path):
            backend_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            candidate = os.path.abspath(os.path.join(backend_root, raw_path))
            if os.path.exists(candidate):
                return candidate
        return None

    @staticmethod
    def reindex_document(db: Session, document_id: int, user: User) -> DocumentResponse:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        DocumentService._verify_document_manage_permission(db=db, course_id=doc.course_id, user=user)

        resolved_path = DocumentService.resolve_physical_file_path(doc)
        if not resolved_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File PDF gốc không còn tồn tại trên ổ đĩa. Vui lòng xóa bản ghi và tải lên lại.",
            )
        doc.file_path = resolved_path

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
    def _merge_page_chunks(chunk_texts: List[str]) -> str:
        """Merge ordered chunks from the same page while deduplicating overlapping boundaries."""
        if not chunk_texts:
            return ""
        merged = chunk_texts[0].strip()
        for nxt_raw in chunk_texts[1:]:
            nxt = nxt_raw.strip()
            if not nxt:
                continue
            if nxt in merged:
                continue
            max_overlap = min(len(merged), len(nxt), 300)
            overlap_len = 0
            for k in range(max_overlap, 15, -1):
                if merged.endswith(nxt[:k]):
                    overlap_len = k
                    break
            if overlap_len > 0:
                merged = merged + nxt[overlap_len:]
            else:
                merged = merged + "\n" + nxt
        return merged

    @staticmethod
    def get_document_page_content(
        db: Session,
        document_id: int,
        page_number: int,
        user: User,
    ) -> DocumentPageContentResponse:
        if page_number < 1:
            raise HTTPException(status_code=400, detail="Số trang phải lớn hơn hoặc bằng 1.")

        doc = DocumentService.get_document_by_id(db=db, document_id=document_id, user=user)

        # Primary path: extract full page directly from physical PDF on disk
        resolved_path = DocumentService.resolve_physical_file_path(doc)
        if resolved_path:
            try:
                page_text, total_pages = PageTrackedExtractor.extract_single_page(
                    file_path=resolved_path,
                    page_number=page_number,
                )
                return DocumentPageContentResponse(
                    document_id=doc.id,
                    document_name=doc.file_name,
                    page_number=page_number,
                    total_pages=total_pages,
                    full_text=page_text,
                    char_count=len(page_text),
                    source="pdf",
                )
            except PDFExtractionError as exc:
                if "vượt quá tổng số trang" in str(exc):
                    raise HTTPException(status_code=404, detail=str(exc))

        # Fallback path: reconstruct full page from persisted DocumentChunk records
        chunks = (
            db.query(DocumentChunk)
            .filter(
                DocumentChunk.document_id == document_id,
                DocumentChunk.page_number == page_number,
            )
            .order_by(DocumentChunk.chunk_index.asc())
            .all()
        )
        if not chunks:
            raise HTTPException(
                status_code=404,
                detail=f"Không tìm thấy nội dung cho trang {page_number} của tài liệu này.",
            )

        reconstructed = DocumentService._merge_page_chunks([c.content for c in chunks])
        total_pages = doc.total_pages or page_number
        return DocumentPageContentResponse(
            document_id=doc.id,
            document_name=doc.file_name,
            page_number=page_number,
            total_pages=total_pages,
            full_text=reconstructed,
            char_count=len(reconstructed),
            source="chunks",
        )

    @staticmethod
    def render_document_page_png(
        db: Session,
        document_id: int,
        page_number: int,
        user: User,
        dpi: int = 150,
    ) -> Tuple[bytes, int, str]:
        if page_number < 1:
            raise HTTPException(status_code=400, detail="Số trang phải lớn hơn hoặc bằng 1.")

        doc = DocumentService.get_document_by_id(db=db, document_id=document_id, user=user)
        resolved_path = DocumentService.resolve_physical_file_path(doc)
        if not resolved_path:
            raise HTTPException(status_code=404, detail="Tài liệu vật lý không tồn tại trên hệ thống.")

        try:
            png_bytes, total_pages = PageTrackedExtractor.render_page_png(
                file_path=resolved_path,
                page_number=page_number,
                dpi=dpi,
            )
            return png_bytes, total_pages, doc.file_name
        except PDFExtractionError as exc:
            msg = str(exc)
            if "vượt quá tổng số trang" in msg:
                raise HTTPException(status_code=404, detail=msg)
            raise HTTPException(status_code=400, detail=msg)

    @staticmethod
    def delete_document(db: Session, document_id: int, user: User) -> None:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        DocumentService._verify_document_manage_permission(db=db, course_id=doc.course_id, user=user)

        file_path = doc.file_path

        # 1. Delete DocumentChunk & Document records in Relational DB first
        db.query(DocumentChunk).filter(DocumentChunk.document_id == document_id).delete()
        db.delete(doc)
        db.commit()

        # 2. Purge all vector chunks for this document_id from ChromaDB
        try:
            get_vector_store().delete_by_document(document_id=document_id)
        except Exception as exc:
            logger.warning("ChromaDB delete_by_document failed for doc %s: %s", document_id, exc)

        # 3. Safely remove physical PDF file on disk (graceful if already deleted)
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as exc:
                logger.warning("Failed to remove file %s: %s", file_path, exc)
