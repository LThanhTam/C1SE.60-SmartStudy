import json
import time
from typing import List, Optional, Generator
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
from app.rag.generator import GroundedAnswerGenerator, LLMServiceError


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

        # Guard: If user explicitly provided empty selected_document_ids, reject with 400
        if query_req.selected_document_ids is not None and len(query_req.selected_document_ids) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error_code": "NO_SOURCES_SELECTED", "message": "Vui lòng chọn ít nhất 1 tài liệu nguồn ở Cột Trái để thực hiện hỏi đáp."}
            )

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

        # 2. Retrieve Top-K course-scoped chunks (scoped by selected_document_ids if specified)
        retriever = CourseScopedRetriever()
        chunks = retriever.retrieve(
            query=query_req.query,
            course_id=session.course_id,
            top_k=query_req.top_k,
            selected_document_ids=query_req.selected_document_ids,
        )

        # 3. Generate Grounded Answer & Citations
        generator = GroundedAnswerGenerator()
        try:
            res = generator.generate(query=query_req.query, chunks=chunks)
        except LLMServiceError as e:
            raise HTTPException(
                status_code=e.status_code,
                detail={"error_code": e.error_code, "message": e.message}
            )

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

    @staticmethod
    def update_session_title(
        db: Session,
        session_id: str,
        title: str,
        user: User,
    ) -> ChatSessionResponse:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên trò chuyện.")

        if session.user_id != user.id and (not user.role or user.role.name != "ADMIN"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền chỉnh sửa phiên trò chuyện này.")

        session.title = title.strip()
        db.commit()
        db.refresh(session)
        return ChatSessionResponse.model_validate(session)

    @staticmethod
    def delete_session(
        db: Session,
        session_id: str,
        user: User,
    ) -> dict:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên trò chuyện.")

        if session.user_id != user.id and (not user.role or user.role.name != "ADMIN"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền xóa phiên trò chuyện này.")

        db.delete(session)
        db.commit()
        return {"status": "success", "message": "Đã xóa phiên trò chuyện thành công."}

    @staticmethod
    def stream_query_rag(
        db: Session,
        session_id: str,
        query_req: ChatQueryRequest,
        user: User,
    ) -> Generator[str, None, None]:
        session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
        if not session:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên trò chuyện.")

        if session.user_id != user.id and (not user.role or user.role.name != "ADMIN"):
            raise HTTPException(status_code=403, detail="Bạn không có quyền truy cập phiên trò chuyện này.")

        # Guard: If user explicitly provided empty selected_document_ids, reject with 400
        if query_req.selected_document_ids is not None and len(query_req.selected_document_ids) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error_code": "NO_SOURCES_SELECTED", "message": "Vui lòng chọn ít nhất 1 tài liệu nguồn ở Cột Trái để thực hiện hỏi đáp."}
            )

        # 1. Record User Message
        user_msg = ChatMessage(
            session_id=session.id,
            role="user",
            content=query_req.query.strip(),
            citations=[],
            has_insufficient_info=False,
        )
        db.add(user_msg)

        if session.title == "Cuộc trò chuyện mới":
            words = query_req.query.strip().split()
            session.title = " ".join(words[:6]) + ("..." if len(words) > 6 else "")

        db.commit()

        # 2. Retrieve Top-K course-scoped chunks (scoped by selected_document_ids if specified)
        retriever = CourseScopedRetriever()
        chunks = retriever.retrieve(
            query=query_req.query,
            course_id=session.course_id,
            top_k=query_req.top_k,
            selected_document_ids=query_req.selected_document_ids,
        )

        # 3. Generate Grounded Answer & Citations
        generator = GroundedAnswerGenerator()
        try:
            res = generator.generate(query=query_req.query, chunks=chunks)
        except LLMServiceError as e:
            err_payload = json.dumps({"error_code": e.error_code, "message": e.message}, ensure_ascii=False)
            yield f"event: error\ndata: {err_payload}\n\n"
            return

        # 4. Save Assistant Message in DB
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

        # 5. Generator yields Server-Sent Events (SSE)
        # Event: start
        start_payload = json.dumps({"session_id": session.id, "query": query_req.query}, ensure_ascii=False)
        yield f"event: start\ndata: {start_payload}\n\n"

        # Event: token (stream words)
        words = res["text"].split(" ")
        for idx, w in enumerate(words):
            token = w + (" " if idx < len(words) - 1 else "")
            token_payload = json.dumps({"token": token}, ensure_ascii=False)
            yield f"event: token\ndata: {token_payload}\n\n"

        # Event: done (full message metadata & citations)
        done_payload = json.dumps({
            "id": assistant_msg.id,
            "session_id": session.id,
            "role": "assistant",
            "content": assistant_msg.content,
            "citations": assistant_msg.citations,
            "has_insufficient_info": assistant_msg.has_insufficient_info,
            "created_at": assistant_msg.created_at.isoformat(),
        }, ensure_ascii=False)
        yield f"event: done\ndata: {done_payload}\n\n"
