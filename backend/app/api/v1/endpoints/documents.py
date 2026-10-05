import os
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.services.document_service import DocumentService
from app.core.rbac import get_current_active_user, require_roles

router = APIRouter()


@router.post("/courses/{course_id}/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_pdf_document(
    course_id: int,
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Upload and ingest a course lecture PDF into the RAG Pipeline.
    Preserves page number metadata, chunks text, creates embeddings, and updates Vector DB.
    """
    return DocumentService.upload_and_ingest_document(
        db=db,
        course_id=course_id,
        file=file,
        title=title,
        user=current_user,
    )


@router.get("/courses/{course_id}/documents", response_model=List[DocumentResponse])
def list_course_documents(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    List all documents in a course.
    """
    return DocumentService.get_course_documents(db=db, course_id=course_id, user=current_user)


@router.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Download or stream PDF document to client.
    """
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc or not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="Tài liệu không tồn tại trên hệ thống.")
    return FileResponse(
        path=doc.file_path,
        media_type="application/pdf",
        filename=doc.file_name,
    )


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Delete a document and purge all its chunk vectors from Vector DB.
    """
    DocumentService.delete_document(db=db, document_id=document_id, user=current_user)
    return None
