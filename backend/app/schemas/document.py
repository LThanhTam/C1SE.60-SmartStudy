from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, computed_field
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
    file_hash: Optional[str] = None
    total_pages: int
    total_chunks: int
    status: DocumentStatus
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    @computed_field
    @property
    def page_count(self) -> int:
        return self.total_pages

    @computed_field
    @property
    def chunk_count(self) -> int:
        return self.total_chunks

    @computed_field
    @property
    def lifecycle_status(self) -> str:
        raw = self.status.value if hasattr(self.status, "value") else str(self.status)
        mapping = {
            "UPLOADED": "pending",
            "PENDING": "pending",
            "PROCESSING": "processing",
            "INDEXED": "indexed",
            "FAILED": "failed",
        }
        return mapping.get(raw.upper(), raw.lower())

    model_config = ConfigDict(from_attributes=True)
