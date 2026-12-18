from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class CitationItem(BaseModel):
    index: Optional[int] = None
    document_id: Optional[int] = None
    document_name: str
    page_number: int
    chunk_index: Optional[int] = None
    snippet: str
    similarity_score: Optional[float] = None


class ChatQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=2000)
    top_k: Optional[int] = Field(None, ge=1, le=10)
    selected_document_ids: Optional[List[int]] = None


class ChatMessageResponse(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    citations: List[CitationItem] = []
    has_insufficient_info: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatSessionCreate(BaseModel):
    title: Optional[str] = "Cuộc trò chuyện mới"


class ChatSessionUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)


class ChatSessionResponse(BaseModel):
    id: str
    course_id: int
    user_id: str
    title: str
    created_at: datetime
    messages: Optional[List[ChatMessageResponse]] = []

    model_config = ConfigDict(from_attributes=True)
