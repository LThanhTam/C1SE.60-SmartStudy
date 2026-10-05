import os
import shutil
import uuid
from typing import List, Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.course import Course, CourseEnrollment
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.rag.extractor import PageTrackedExtractor, EmptyTextLayerError, PDFExtractionError
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import get_embedding_service
from app.rag.vector_store import get_vector_store


class DocumentService:
    @staticmethod
    def upload_and_ingest_document(
        db: Session,
        course_id: int,
        file: UploadFile,
        title: Optional[str],
        user: User,
    ) -> DocumentResponse:
        # 1. Check Course existence and permission
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên phụ trách môn học mới có quyền tải tài liệu lên."
            )

        # 2. Check File Type (PDF required)
        orig_name = file.filename or "document.pdf"
        if not orig_name.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hệ thống chỉ hỗ trợ định dạng tài liệu PDF (.pdf)."
            )

        # 3. Read & Check File Size (Max 25MB)
        content = file.file.read()
        file_size = len(content)
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if file_size > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dung lượng file vượt quá giới hạn cho phép ({settings.MAX_UPLOAD_SIZE_MB}MB)."
            )
        if file_size < 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File PDF rỗng hoặc không hợp lệ."
            )

        # 4. Save to Disk
        course_dir = os.path.join(settings.UPLOAD_DIR, f"course_{course_id}")
        os.makedirs(course_dir, exist_ok=True)
        unique_file_name = f"{uuid.uuid4().hex[:8]}_{orig_name}"
        save_path = os.path.join(course_dir, unique_file_name)

        with open(save_path, "wb") as f_out:
            f_out.write(content)

        # 5. Create Document Record
        doc = Document(
            course_id=course_id,
            uploader_id=user.id,
            title=title or orig_name.replace(".pdf", ""),
            file_name=orig_name,
            file_path=save_path,
            file_size=file_size,
            mime_type="application/pdf",
            status=DocumentStatus.PROCESSING,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # 6. Execute RAG Ingestion Pipeline
        try:
            # Step A: Page-Tracked Text Extraction
            pages = PageTrackedExtractor.extract_pages(save_path)
            doc.total_pages = len(pages)

            # Step B: Recursive Page-Aware Chunking
            chunker = RecursivePageChunker(
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP,
            )
            chunks = chunker.chunk_pages(
                pages=pages,
                course_id=course_id,
                document_id=doc.id,
                doc_name=doc.file_name,
            )
            doc.total_chunks = len(chunks)

            # Step C: Embeddings Generation
            embedder = get_embedding_service()
            chunk_texts = [c.text for c in chunks]
            embeddings = embedder.embed_documents(chunk_texts)

            # Step D: Index into ChromaDB Vector Store
            vector_store = get_vector_store()
            vector_ids = vector_store.add_chunks(chunks=chunks, embeddings=embeddings)

            # Step E: Persist Chunks in Relational DB
            for idx, c in enumerate(chunks):
                db_chunk = DocumentChunk(
                    document_id=doc.id,
                    course_id=course_id,
                    chunk_index=c.chunk_index,
                    page_number=c.page_number,
                    content=c.text,
                    token_count=c.token_count,
                    vector_id=vector_ids[idx] if idx < len(vector_ids) else None,
                )
                db.add(db_chunk)

            doc.status = DocumentStatus.INDEXED
            doc.error_message = None
            db.commit()
            db.refresh(doc)

        except EmptyTextLayerError as e:
            doc.status = DocumentStatus.FAILED
            doc.error_message = str(e)
            db.commit()
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            doc.status = DocumentStatus.FAILED
            doc.error_message = f"Lỗi xử lý tài liệu: {str(e)}"
            db.commit()
            raise HTTPException(status_code=500, detail=f"Lỗi xử lý Ingestion: {str(e)}")

        return DocumentResponse.model_validate(doc)

    @staticmethod
    def get_course_documents(db: Session, course_id: int, user: User) -> List[DocumentResponse]:
        # Verify access permission
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        docs = db.query(Document).filter(Document.course_id == course_id).all()
        return [DocumentResponse.model_validate(d) for d in docs]

    @staticmethod
    def delete_document(db: Session, document_id: int, user: User) -> None:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu.")

        course = db.query(Course).filter(Course.id == doc.course_id).first()
        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and (not course or course.creator_id != user.id):
            raise HTTPException(status_code=403, detail="Chỉ Giảng viên hoặc Admin mới có quyền xóa tài liệu này.")

        # 1. Clean from Vector Store
        try:
            get_vector_store().delete_by_document(document_id=document_id)
        except Exception:
            pass

        # 2. Remove physical file
        if os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except OSError:
                pass

        # 3. Remove DB record (chunks cascade deleted)
        db.delete(doc)
        db.commit()
