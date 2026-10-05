from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.course import Course, CourseEnrollment
from app.models.chat import ChatSession, ChatMessage
from app.models.user import User
from app.schemas.chat import (
    ChatQueryRequest,
    ChatMessageResponse,
    ChatSessionResponse,
    CitationItem,
)
from app.rag.retriever import CourseScopedRetriever
from app.rag.generator import GroundedAnswerGenerator


class ChatService:
    @staticmethod
    def create_session(
        db: Session,
        course_id: int,
        title: Optional[str],
        user: User,
    ) -> ChatSessionResponse:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        session = ChatSession(
            course_id=course_id,
            user_id=user.id,
            title=title or "Cuộc trò chuyện mới",
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return ChatSessionResponse.model_validate(session)

    @staticmethod
    def get_course_sessions(
        db: Session,
        course_id: int,
        user: User,
    ) -> List[ChatSessionResponse]:
        sessions = db.query(ChatSession).filter(
            ChatSession.course_id == course_id,
            ChatSession.user_id == user.id,
        ).order_by(ChatSession.created_at.desc()).all()
        return [ChatSessionResponse.model_validate(s) for s in sessions]

    @staticmethod
    def get_session_messages(
        db: Session,
        session_id: str,
        user: User,
    ) -> List[ChatMessageResponse]:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên trò chuyện.")

        if session.user_id != user.id and (not user.role or user.role.name != "ADMIN"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền truy cập phiên trò chuyện này.")

        messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at.asc()).all()

        return [ChatMessageResponse.model_validate(m) for m in messages]

    @staticmethod
    def query_rag(
        db: Session,
        session_id: str,
        query_req: ChatQueryRequest,
        user: User,
    ) -> ChatMessageResponse:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên trò chuyện.")

        if session.user_id != user.id and (not user.role or user.role.name != "ADMIN"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền truy cập phiên trò chuyện này.")

        # 1. Record User Message
        user_msg = ChatMessage(
            session_id=session.id,
            role="user",
            content=query_req.query.strip(),
            citations=[],
            has_insufficient_info=False,
        )
        db.add(user_msg)

        # Auto-update session title if default
        if session.title == "Cuộc trò chuyện mới":
            words = query_req.query.strip().split()
            session.title = " ".join(words[:6]) + ("..." if len(words) > 6 else "")

        db.commit()

        # 2. Retrieve Top-K course-scoped chunks
        retriever = CourseScopedRetriever()
        chunks = retriever.retrieve(
            query=query_req.query,
            course_id=session.course_id,
            top_k=query_req.top_k,
        )

        # 3. Generate Grounded Answer & Citations
        generator = GroundedAnswerGenerator()
        res = generator.generate(query=query_req.query, chunks=chunks)

        # 4. Record Assistant Message
        assistant_msg = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=res["text"],
            citations=res["citations"],
            has_insufficient_info=res["has_insufficient_info"],
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        return ChatMessageResponse.model_validate(assistant_msg)
