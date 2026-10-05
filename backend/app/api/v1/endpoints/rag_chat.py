from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatMessageResponse,
    ChatQueryRequest,
)
from app.services.chat_service import ChatService
from app.core.rbac import get_current_active_user

router = APIRouter()


@router.post("/courses/{course_id}/chat-sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    course_id: int,
    session_in: ChatSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Create a new course-scoped chat session for the current student.
    """
    return ChatService.create_session(
        db=db,
        course_id=course_id,
        title=session_in.title,
        user=current_user,
    )


@router.get("/courses/{course_id}/chat-sessions", response_model=List[ChatSessionResponse])
def get_user_sessions(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    List past chat sessions in this course.
    """
    return ChatService.get_course_sessions(db=db, course_id=course_id, user=current_user)


@router.get("/chat-sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
def get_session_messages(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get full conversation history in a chat session.
    """
    return ChatService.get_session_messages(db=db, session_id=session_id, user=current_user)


@router.post("/chat-sessions/{session_id}/query", response_model=ChatMessageResponse)
def ask_question_rag(
    session_id: str,
    query_req: ChatQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Submit natural-language query to SmartStudy RAG Pipeline.
    Retrieves course-isolated Top-K chunks, generates grounded answer,
    returns traceable citations [Document, Page] or handles insufficient info.
    """
    return ChatService.query_rag(
        db=db,
        session_id=session_id,
        query_req=query_req,
        user=current_user,
    )
