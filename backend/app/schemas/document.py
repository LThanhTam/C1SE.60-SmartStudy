from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.document import DocumentStatus


class DocumentBase(BaseModel):
    title: str
    file_name: str
    file_size: int
    mime_type: str = "application/pdf"


class DocumentResponse(DocumentBase):
    id: int
    course_id: int
    uploader_id: str
    total_pages: int
    total_chunks: int
    status: DocumentStatus
    error_message: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
