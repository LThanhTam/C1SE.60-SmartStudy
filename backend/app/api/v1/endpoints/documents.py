import os
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status, HTTPException
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentPageContentResponse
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
    Upload and ingest a PDF into the RAG Pipeline (Course Lecturer and Admin only).
    Validates %PDF- magic bytes, SHA-256 uniqueness, NFKC extraction, page-tracked chunking,
    and batched ChromaDB vector indexing.
    """
    return DocumentService.upload_and_ingest_document(
        db=db,
        course_id=course_id,
        file=file,
        title=title,
        user=current_user,
    )


@router.post("/documents/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_pdf_document_alias(
    course_id: int = Form(...),
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Alias endpoint for uploading and ingesting a PDF document into a course (Lecturer or Admin only).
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
    List all documents in a course (requires course enrollment for Students).
    """
    return DocumentService.get_course_documents(db=db, course_id=course_id, user=current_user)


@router.get("/documents", response_model=List[DocumentResponse])
def list_documents_by_course_query(
    course_id: int = Query(..., description="Course ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Query-param alias to list documents in a course.
    """
    return DocumentService.get_course_documents(db=db, course_id=course_id, user=current_user)


@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document_status(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get single document metadata & live indexing lifecycle status.
    """
    doc = DocumentService.get_document_by_id(db=db, document_id=document_id, user=current_user)
    return DocumentResponse.model_validate(doc)


@router.post("/documents/{document_id}/reindex", response_model=DocumentResponse)
@router.post("/documents/{document_id}/retry", response_model=DocumentResponse)
def reindex_pdf_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Re-index / Retry embedding & ChromaDB ingestion for a document (Course Lecturer or Admin only).
    """
    return DocumentService.reindex_document(db=db, document_id=document_id, user=current_user)


@router.get("/documents/{document_id}/pages/{page_number}", response_model=DocumentPageContentResponse)
def get_document_page_content(
    document_id: int,
    page_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Retrieve complete, untruncated text content for a specific 1-indexed page of a document.
    """
    return DocumentService.get_document_page_content(
        db=db,
        document_id=document_id,
        page_number=page_number,
        user=current_user,
    )


@router.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    inline: bool = Query(False, description="Render inline in embedded PDF viewer"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Download or stream PDF document to an authorized user (enrolled Student, Lecturer, or Admin).
    Supports ?inline=true for embedded PDF page preview.
    """
    doc = DocumentService.get_document_by_id(db=db, document_id=document_id, user=current_user)
    resolved_path = DocumentService.resolve_physical_file_path(doc)
    if not resolved_path:
        raise HTTPException(status_code=404, detail="Tài liệu vật lý không tồn tại trên hệ thống.")
    disposition = "inline" if inline else "attachment"
    return FileResponse(
        path=resolved_path,
        media_type="application/pdf",
        filename=doc.file_name,
        content_disposition_type=disposition,
        headers={
            "Accept-Ranges": "bytes",
            "Cache-Control": "private, max-age=300",
        },
    )


@router.get("/documents/{document_id}/file")
@router.get("/documents/{document_id}/preview")
def view_document_file_inline(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Stream original PDF inline with HTTP Range support for Citation Drawer full-page PDF viewer.
    """
    doc = DocumentService.get_document_by_id(db=db, document_id=document_id, user=current_user)
    resolved_path = DocumentService.resolve_physical_file_path(doc)
    if not resolved_path:
        raise HTTPException(status_code=404, detail="Tài liệu vật lý không tồn tại trên hệ thống.")
    return FileResponse(
        path=resolved_path,
        media_type="application/pdf",
        filename=doc.file_name,
        content_disposition_type="inline",
        headers={
            "Accept-Ranges": "bytes",
            "Cache-Control": "private, max-age=300",
        },
    )


@router.get("/documents/{document_id}/pages/{page_number}/render")
def render_document_page_image(
    document_id: int,
    page_number: int,
    dpi: int = Query(150, ge=72, le=250, description="Render DPI for high-resolution page PNG"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Fallback endpoint: renders a crisp PNG image of the requested 1-indexed PDF page via PyMuPDF
    in case the user's browser blocks inline PDF embedding.
    """
    png_bytes, total_pages, _ = DocumentService.render_document_page_png(
        db=db,
        document_id=document_id,
        page_number=page_number,
        user=current_user,
        dpi=dpi,
    )
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={
            "X-Total-Pages": str(total_pages),
            "Cache-Control": "private, max-age=300",
            "Content-Disposition": f'inline; filename="doc_{document_id}_p{page_number}.png"',
        },
    )


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Cascading delete: purges vector chunks in ChromaDB, deletes physical PDF file,
    and removes Document + DocumentChunk rows in Relational DB.
    """
    DocumentService.delete_document(db=db, document_id=document_id, user=current_user)
    return None
