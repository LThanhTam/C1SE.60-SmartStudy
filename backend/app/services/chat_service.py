import json
import logging
import time
from typing import List, Optional, Generator
from fastapi import HTTPException, status
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.models.course import Course, CourseEnrollment
from app.models.document import Document, DocumentStatus
from app.models.chat import ChatSession, ChatMessage
from app.models.user import User
from app.schemas.chat import (
    ChatQueryRequest,
    ChatMessageResponse,
    ChatSessionResponse,
    CitationItem,
)
from app.services.course_service import CourseService
from app.services.rag_config_service import RAGConfigService
from app.rag.retriever import CourseScopedRetriever
from app.rag.generator import GroundedAnswerGenerator, LLMServiceError

logger = logging.getLogger(__name__)


class ChatService:
    @staticmethod
    def _resolve_valid_doc_ids(
        db: Session,
        course_id: int,
        selected_document_ids: Optional[List[int]],
    ) -> Optional[List[int]]:
        """
        Ensures strict course & INDEXED-status isolation for selected_document_ids.
        If None is passed, scopes to all INDEXED documents of the course.
        """
        if selected_document_ids is not None:
            if len(selected_document_ids) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "error_code": "NO_SOURCES_SELECTED",
                        "message": "Vui lòng chọn ít nhất 1 tài liệu nguồn ở Cột Trái để thực hiện hỏi đáp.",
                    },
                )
            valid_docs = db.query(Document.id).filter(
                Document.course_id == course_id,
                Document.id.in_(selected_document_ids),
                Document.status == DocumentStatus.INDEXED,
            ).all()
            return [r[0] for r in valid_docs]

        # When None, restrict to all INDEXED documents in this course
        indexed_docs = db.query(Document.id).filter(
            Document.course_id == course_id,
            Document.status == DocumentStatus.INDEXED,
        ).all()
        return [r[0] for r in indexed_docs]

    @staticmethod
    def create_session(
        db: Session,
        course_id: int,
        title: Optional[str],
        user: User,
    ) -> ChatSessionResponse:
        # Enforce RBAC course enrollment check
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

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
        # Enforce RBAC course enrollment check
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

        sessions = (
            db.query(ChatSession)
            .filter(
                ChatSession.course_id == course_id,
                ChatSession.user_id == user.id,
            )
            .order_by(ChatSession.created_at.desc())
            .all()
        )
        return [
            ChatSessionResponse(
                id=s.id,
                course_id=s.course_id,
                user_id=s.user_id,
                title=s.title,
                created_at=s.created_at,
                messages=[],
            )
            for s in sessions
        ]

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

        CourseService.get_course_by_id(db=db, course_id=session.course_id, user=user)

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

        CourseService.get_course_by_id(db=db, course_id=session.course_id, user=user)

        valid_doc_ids = ChatService._resolve_valid_doc_ids(
            db=db,
            course_id=session.course_id,
            selected_document_ids=query_req.selected_document_ids,
        )

        # 1. Retrieve Top-K course-scoped chunks (scoped strictly to course_id & valid_doc_ids)
        rag_cfg = RAGConfigService.get_config(db)
        effective_top_k = query_req.top_k if query_req.top_k is not None else rag_cfg.top_k
        retriever = CourseScopedRetriever()
        chunks = retriever.retrieve(
            query=query_req.query,
            course_id=session.course_id,
            top_k=effective_top_k,
            threshold=rag_cfg.cosine_threshold,
            selected_document_ids=valid_doc_ids,
        ) if valid_doc_ids else []

        # 2. Generate Grounded Answer & Citations BEFORE committing messages so errors don't leave orphan records
        generator = GroundedAnswerGenerator()
        try:
            res = generator.generate(query=query_req.query, chunks=chunks)
        except LLMServiceError as e:
            raise HTTPException(
                status_code=e.status_code,
                detail={"error_code": e.error_code, "message": e.message}
            )

        # 3. Record User Message & Assistant Message atomically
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

        CourseService.get_course_by_id(db=db, course_id=session.course_id, user=user)

        valid_doc_ids = ChatService._resolve_valid_doc_ids(
            db=db,
            course_id=session.course_id,
            selected_document_ids=query_req.selected_document_ids,
        )

        rag_cfg = RAGConfigService.get_config(db)
        effective_top_k = query_req.top_k if query_req.top_k is not None else rag_cfg.top_k
        effective_threshold = rag_cfg.cosine_threshold
        session_id_val = session.id
        course_id_val = session.course_id
        needs_auto_title = session.title == "Cuộc trò chuyện mới"

        # Release pooled DB connection before long-lived SSE generation in production;
        # keep Connection-bound test sessions (e.g. pytest transactional fixture) intact.
        bind = db.get_bind()
        use_existing_session = isinstance(bind, Connection)
        if not use_existing_session:
            db.close()

        def _event_generator() -> Generator[str, None, None]:
            retriever = CourseScopedRetriever()
            chunks = retriever.retrieve(
                query=query_req.query,
                course_id=course_id_val,
                top_k=effective_top_k,
                threshold=effective_threshold,
                selected_document_ids=valid_doc_ids,
            ) if valid_doc_ids else []

            start_payload = json.dumps({"session_id": session_id_val, "query": query_req.query}, ensure_ascii=False)
            yield f"event: start\ndata: {start_payload}\n\n"

            generator = GroundedAnswerGenerator()
            final_res = None
            try:
                for ev in generator.stream_generate(query=query_req.query, chunks=chunks):
                    if ev.get("type") == "token":
                        token_payload = json.dumps({"token": ev["token"]}, ensure_ascii=False)
                        yield f"event: token\ndata: {token_payload}\n\n"
                    elif ev.get("type") == "done":
                        final_res = ev
            except LLMServiceError as e:
                err_payload = json.dumps({"error_code": e.error_code, "message": e.message}, ensure_ascii=False)
                yield f"event: error\ndata: {err_payload}\n\n"
                return
            except Exception as exc:
                logger.warning("Unexpected error during RAG SSE stream: %s", exc)
                err_payload = json.dumps({"error_code": "STREAM_ERROR", "message": "Lỗi xử lý luồng phản hồi AI."}, ensure_ascii=False)
                yield f"event: error\ndata: {err_payload}\n\n"
                return

            if not final_res:
                return

            write_db = db if use_existing_session else Session(bind=bind, autocommit=False, autoflush=False)
            try:
                user_msg = ChatMessage(
                    session_id=session_id_val,
                    role="user",
                    content=query_req.query.strip(),
                    citations=[],
                    has_insufficient_info=False,
                )
                write_db.add(user_msg)

                if needs_auto_title:
                    session_row = write_db.query(ChatSession).filter(ChatSession.id == session_id_val).first()
                    if session_row and session_row.title == "Cuộc trò chuyện mới":
                        words = query_req.query.strip().split()
                        session_row.title = " ".join(words[:6]) + ("..." if len(words) > 6 else "")

                assistant_msg = ChatMessage(
                    session_id=session_id_val,
                    role="assistant",
                    content=final_res["text"],
                    citations=final_res["citations"],
                    has_insufficient_info=final_res["has_insufficient_info"],
                )
                write_db.add(assistant_msg)
                write_db.commit()
                write_db.refresh(assistant_msg)

                done_payload = json.dumps({
                    "id": assistant_msg.id,
                    "session_id": session_id_val,
                    "role": "assistant",
                    "content": assistant_msg.content,
                    "citations": assistant_msg.citations,
                    "has_insufficient_info": assistant_msg.has_insufficient_info,
                    "created_at": assistant_msg.created_at.isoformat(),
                }, ensure_ascii=False)
            except Exception as exc:
                write_db.rollback()
                logger.warning("Failed to persist streamed chat messages: %s", exc)
                err_payload = json.dumps({"error_code": "DB_ERROR", "message": "Không thể lưu lịch sử cuộc trò chuyện."}, ensure_ascii=False)
                yield f"event: error\ndata: {err_payload}\n\n"
                return
            finally:
                if not use_existing_session:
                    write_db.close()

            yield f"event: done\ndata: {done_payload}\n\n"

        return _event_generator()
