import io
import json
import os
import warnings
from types import SimpleNamespace

import httpx
import pymupdf
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event, text
from sqlalchemy.exc import IntegrityError, SADeprecationWarning
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import app.initial_data as initial_data
import app.services.course_service as course_service_mod
import app.services.document_service as document_service_mod
import app.services.study_advisor_service as advisor_mod
from app.config import settings
from app.database import Base, _configure_sqlite_pragmas
from app.models.chat import ChatMessage, ChatSession
from app.models.course import Course
from app.models.document import Document, DocumentStatus
from app.models.quiz import QuizQuestion
from app.models.role import Role
from app.models.user import User
from app.rag.embedder import OpenAIEmbeddingService, get_embedding_service
from app.rag.evaluator import BenchmarkEvaluator
from app.rag.extractor import PageTrackedExtractor
from app.rag.generator import GeminiLLMService, OpenAILLMService
from app.rag.quiz_generator import QuizGenerator
from app.rag.retriever import RetrievedChunk
from app.rag.vector_store import get_vector_store
from app.schemas.chat import ChatQueryRequest
from app.schemas.user import AdminCreateUserRequest, UserCreate
from app.services.auth_service import AuthService
from app.services.chat_service import ChatService
from app.services.course_service import CourseService
from app.services.document_service import DocumentService
from app.services.study_advisor_service import StudyAdvisorService
from app.services.user_service import UserService


_TRACKED_COURSE_IDS: list[int] = []


@pytest.fixture(autouse=True)
def _cleanup_test_vectors():
    real_vs = get_vector_store()
    _TRACKED_COURSE_IDS.clear()
    yield
    for cid in _TRACKED_COURSE_IDS:
        try:
            real_vs.delete_by_course(course_id=cid)
        except Exception:
            pass
    _TRACKED_COURSE_IDS.clear()


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _register_student_and_login(client, email: str, full_name: str) -> dict:
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": full_name,
            "password": "Password@123",
            "role_name": "STUDENT",
        },
    )
    assert reg.status_code == 201
    return _auth_headers(client, email, "Password@123")


def _make_rich_pdf_bytes(num_pages: int = 2) -> bytes:
    doc = pymupdf.open()
    topics = [
        (
            "Agile Scrum emphasizes iterative incremental software delivery where the Product Owner "
            "maintains a prioritized Product Backlog across every sprint cycle.\n"
            "The Scrum Master facilitates daily standups and removes organizational blockers quickly.\n"
            "Cross-functional development teams produce a potentially shippable product increment."
        ),
        (
            "Functional requirements specify observable behaviors and capabilities of software systems.\n"
            "Non-functional requirements define measurable quality attributes such as latency and availability.\n"
            "Requirements traceability matrices link stakeholder needs directly to verification test cases."
        ),
    ]
    for idx in range(num_pages):
        page = doc.new_page()
        page.insert_textbox(pymupdf.Rect(40, 40, 550, 780), topics[idx % len(topics)], fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def _setup_course_with_pdf(client, code: str = "CMU-AUDIT-FIX"):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    c_res = client.post(
        "/api/v1/courses/",
        json={
            "course_code": code,
            "title": f"Course {code}",
            "description": "Audit fix regression test course",
        },
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_data = c_res.json()
    course_id = course_data["id"]
    _TRACKED_COURSE_IDS.append(course_id)

    up_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Lecture_Audit.pdf", io.BytesIO(_make_rich_pdf_bytes()), "application/pdf")},
        headers=lec_headers,
    )
    assert up_res.status_code == 201
    doc_id = up_res.json()["id"]
    return lec_headers, course_id, course_data["enrollment_code"], doc_id


def test_finding_1_production_admin_bootstrap(monkeypatch):
    mem_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=mem_engine)
    monkeypatch.setattr(initial_data, "engine", mem_engine)
    monkeypatch.setattr(settings, "SEED_DEMO_USERS", False)

    try:
        # Invalid bootstrap passwords fail startup guard loudly
        for bad_pw in ("short", "ắ" * 30):
            monkeypatch.setattr(settings, "INITIAL_ADMIN_EMAIL", "admin@prod.edu.vn")
            monkeypatch.setattr(settings, "INITIAL_ADMIN_PASSWORD", bad_pw)
            with Session(mem_engine) as db:
                with pytest.raises(RuntimeError, match="INITIAL_ADMIN_PASSWORD"):
                    initial_data.init_db(db)

        # Valid env bootstrap creates exactly one production Admin and skips demo users
        monkeypatch.setattr(settings, "INITIAL_ADMIN_EMAIL", "  ProdAdmin@DuyTan.edu.vn ")
        monkeypatch.setattr(settings, "INITIAL_ADMIN_PASSWORD", "StrongProd@123")
        with Session(mem_engine) as db:
            initial_data.init_db(db)
            initial_data.init_db(db)  # Idempotent repeat
            users = db.query(User).all()
            assert len(users) == 1
            assert users[0].email == "prodadmin@duytan.edu.vn"
            assert users[0].role.name == "ADMIN"
            assert db.query(User).filter(User.email == "admin@smartstudy.edu.vn").first() is None
    finally:
        Base.metadata.drop_all(bind=mem_engine)
        mem_engine.dispose()


def test_finding_2_bcrypt_72_byte_password_validation(client):
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    stu_id = client.get("/api/v1/auth/me", headers=stu_headers).json()["id"]

    # 40 accented Vietnamese characters = 80 UTF-8 bytes (> 72-byte bcrypt limit)
    over_utf8 = "á" * 40
    over_ascii = "A" * 73

    assert (
        client.post(
            "/api/v1/auth/register",
            json={"email": "byte1@duytan.edu.vn", "full_name": "Byte One", "password": over_utf8, "role_name": "STUDENT"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/auth/register-student",
            json={
                "email": "28211109999@duytan.edu.vn",
                "full_name": "Byte Student",
                "mssv": "28211109999",
                "password": over_utf8,
            },
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/auth/change-password",
            json={"current_password": "Password@123", "new_password": over_utf8},
            headers=stu_headers,
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/admin/users",
            json={"email": "byte_admin_created@duytan.edu.vn", "full_name": "Created", "password": over_ascii, "role": "LECTURER"},
            headers=adm_headers,
        ).status_code
        == 422
    )
    assert (
        client.put(
            f"/api/v1/admin/users/{stu_id}/reset-password",
            json={"new_password": over_ascii},
            headers=adm_headers,
        ).status_code
        == 422
    )

    # Short (< 8 chars) new_password on change-password still returns 400 (not 422)
    assert (
        client.post(
            "/api/v1/auth/change-password",
            json={"current_password": "Password@123", "new_password": "short"},
            headers=stu_headers,
        ).status_code
        == 400
    )


def test_finding_3_private_quiz_submit_isolation(client, db_session):
    _, course_id, enroll_code, doc_id = _setup_course_with_pdf(client, code="CMU-F3-PRIV")
    stu_a = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    stu_b = _register_student_and_login(client, "student_b_f3@duytan.edu.vn", "Student B")

    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_a).status_code == 200
    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_b).status_code == 200

    gen = client.post(
        "/api/v1/quizzes/generate",
        json={"course_id": course_id, "selected_document_ids": [doc_id], "num_questions": 20, "difficulty": "mixed"},
        headers=stu_a,
    )
    assert gen.status_code == 201
    quiz_id = gen.json()["id"]
    first_q = db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_id).first()

    # Student B enrolled in same course cannot submit Student A's self-practice quiz
    blocked = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={"answers": [{"question_id": first_q.id, "selected_option": first_q.correct_option}], "duration_seconds": 30},
        headers=stu_b,
    )
    assert blocked.status_code == 403


def test_finding_5_embedding_failure_preserves_vectors_and_delete_commits_db_first(client, db_session, monkeypatch):
    _, course_id, _, doc_id = _setup_course_with_pdf(client, code="CMU-F5-ORDER")
    lec_user = db_session.query(User).filter(User.email == "lecturer1@duytan.edu.vn").first()
    doc = db_session.query(Document).filter(Document.id == doc_id).first()

    vector_delete_calls = []

    class _SpyVectorStore:
        def delete_by_document(self, document_id: int):
            vector_delete_calls.append(("doc", document_id))

        def delete_by_course(self, course_id: int):
            vector_delete_calls.append(("course", course_id))

        def add_chunks(self, **kwargs):
            return []

    class _BrokenEmbedder:
        def embed_documents(self, texts, batch_size=32):
            raise RuntimeError("Embedding provider failure")

    monkeypatch.setattr(document_service_mod, "get_vector_store", lambda: _SpyVectorStore())
    monkeypatch.setattr(document_service_mod, "get_embedding_service", lambda: _BrokenEmbedder())

    with pytest.raises(HTTPException) as exc_info:
        DocumentService._run_ingestion_pipeline(db_session, doc)
    assert exc_info.value.status_code == 500
    assert vector_delete_calls == []
    db_session.refresh(doc)
    assert doc.status == DocumentStatus.FAILED

    class _BrokenVectorStore:
        def delete_by_document(self, document_id: int):
            raise RuntimeError("Chroma unreachable")

        def delete_by_course(self, course_id: int):
            raise RuntimeError("Chroma unreachable")

    monkeypatch.setattr(document_service_mod, "get_vector_store", lambda: _BrokenVectorStore())
    monkeypatch.setattr(course_service_mod, "get_vector_store", lambda: _BrokenVectorStore())

    DocumentService.delete_document(db_session, doc_id, lec_user)
    assert db_session.query(Document).filter(Document.id == doc_id).first() is None

    CourseService.delete_course(db_session, course_id, lec_user)
    assert db_session.query(Course).filter(Course.id == course_id).first() is None


def test_finding_6_top_k_bounds_and_integrity_error_handling(client):
    _, course_id, enroll_code, doc_id = _setup_course_with_pdf(client, code="CMU-F6-TOPK")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers).status_code == 200

    sess_id = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "TopK Bounds"},
        headers=stu_headers,
    ).json()["id"]

    assert (
        client.post(
            f"/api/v1/chat-sessions/{sess_id}/query",
            json={"query": "Agile Scrum", "top_k": 0, "selected_document_ids": [doc_id]},
            headers=stu_headers,
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/v1/chat-sessions/{sess_id}/query",
            json={"query": "Agile Scrum", "top_k": 11, "selected_document_ids": [doc_id]},
            headers=stu_headers,
        ).status_code
        == 422
    )
    ok_res = client.post(
        f"/api/v1/chat-sessions/{sess_id}/query",
        json={"query": "Agile Scrum là gì?", "selected_document_ids": [doc_id]},
        headers=stu_headers,
    )
    assert ok_res.status_code == 200

    # IntegrityError race on commit maps cleanly in UserService and AuthService
    iso_engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=iso_engine)
    try:
        with Session(iso_engine) as iso_db:
            iso_db.add(Role(name="LECTURER", description="Lecturer"))
            iso_db.add(Role(name="STUDENT", description="Student"))
            iso_db.commit()

            orig_commit = iso_db.commit

            def _raise_integrity():
                raise IntegrityError("INSERT", {}, Exception("UNIQUE constraint failed"))

            iso_db.commit = _raise_integrity
            with pytest.raises(HTTPException) as user_exc:
                UserService.create_user(
                    iso_db,
                    AdminCreateUserRequest(email="race1@duytan.edu.vn", full_name="Race One", role="LECTURER"),
                )
            assert user_exc.value.status_code == 409

            with pytest.raises(HTTPException) as auth_exc:
                AuthService.register_user(
                    iso_db,
                    UserCreate(email="race2@duytan.edu.vn", full_name="Race Two", password="Password@123", role_name="STUDENT"),
                )
            assert auth_exc.value.status_code == 400
            iso_db.commit = orig_commit
    finally:
        Base.metadata.drop_all(bind=iso_engine)
        iso_engine.dispose()


def test_finding_7_analytics_class_excludes_student_private_practice(client, db_session):
    lec_headers, course_id, enroll_code, doc_id = _setup_course_with_pdf(client, code="CMU-F7-ANA")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers).status_code == 200

    gen = client.post(
        "/api/v1/quizzes/generate",
        json={"course_id": course_id, "selected_document_ids": [doc_id], "num_questions": 20, "difficulty": "easy"},
        headers=stu_headers,
    )
    assert gen.status_code == 201
    quiz_id = gen.json()["id"]
    questions = db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_id).all()
    assert (
        client.post(
            f"/api/v1/quizzes/{quiz_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": q.correct_option} for q in questions], "duration_seconds": 60},
            headers=stu_headers,
        ).status_code
        == 200
    )

    lec_ana = client.get(f"/api/v1/courses/{course_id}/analytics", headers=lec_headers).json()
    stu_ana = client.get(f"/api/v1/courses/{course_id}/analytics", headers=stu_headers).json()
    assert lec_ana["scope"] == "class"
    assert lec_ana["overview"]["total_attempts"] == 0
    assert stu_ana["scope"] == "personal"
    assert stu_ana["overview"]["total_attempts"] == 1


def test_finding_8_sqlite_pragmas_and_sse_session_release(tmp_path):
    db_file = tmp_path / "sse_wal.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    file_engine = create_engine(db_url, connect_args={"check_same_thread": False})
    event.listen(file_engine, "connect", _configure_sqlite_pragmas)
    Base.metadata.create_all(bind=file_engine)

    try:
        with file_engine.connect() as conn:
            busy_timeout = conn.execute(text("PRAGMA busy_timeout")).scalar()
            journal_mode = str(conn.execute(text("PRAGMA journal_mode")).scalar()).lower()
            assert busy_timeout == 5000
            assert journal_mode == "wal"

        with Session(file_engine) as seed_db:
            role = Role(name="STUDENT", description="Student")
            seed_db.add(role)
            seed_db.commit()
            user = User(email="sse_u@duytan.edu.vn", full_name="SSE User", hashed_password="x", role_id=role.id, is_active=True)
            seed_db.add(user)
            seed_db.commit()
            course = Course(course_code="SSE-101", title="SSE Course", enrollment_code="SSE101", creator_id=user.id)
            seed_db.add(course)
            seed_db.commit()
            session = ChatSession(course_id=course.id, user_id=user.id, title="Cuộc trò chuyện mới")
            seed_db.add(session)
            seed_db.commit()
            user_id = user.id
            session_id = session.id

        req_db = Session(bind=file_engine, autocommit=False, autoflush=False)
        req_user = req_db.query(User).filter(User.id == user_id).first()
        orig_close = req_db.close
        close_called = False

        def _spy_close():
            nonlocal close_called
            close_called = True
            orig_close()

        req_db.close = _spy_close

        gen = ChatService.stream_query_rag(
            db=req_db,
            session_id=session_id,
            query_req=ChatQueryRequest(query="Scrum là gì?"),
            user=req_user,
        )
        # Pooled connection is released BEFORE streaming events are consumed
        assert close_called is True

        events_text = "".join(list(gen))
        assert "event: start" in events_text
        assert "event: done" in events_text

        with Session(file_engine) as verify_db:
            msgs = (
                verify_db.query(ChatMessage)
                .filter(ChatMessage.session_id == session_id)
                .order_by(ChatMessage.created_at.asc())
                .all()
            )
            assert [m.role for m in msgs] == ["user", "assistant"]
    finally:
        Base.metadata.drop_all(bind=file_engine)
        file_engine.dispose()


def test_finding_9_pymupdf_extraction_without_fitz_warning(tmp_path):
    pdf_path = tmp_path / "clean_pymupdf.pdf"
    pdf_path.write_bytes(_make_rich_pdf_bytes(num_pages=2))

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        pages = PageTrackedExtractor.extract_pages(str(pdf_path))

    assert len(pages) == 2
    assert not any("fitz" in str(w.message).lower() for w in caught)


def test_finding_10_quiz_generator_resilience_and_source_document_id(monkeypatch):
    llm_json = json.dumps([
        {"question_text": "Invalid item missing options", "options": ["Only one"]},
        {
            "question_index": "bad_idx",
            "question_text": "Vai trò nào duy trì và sắp xếp ưu tiên Product Backlog trong Scrum?",
            "options": ["Product Owner", "Scrum Master", "QA Tester", "Release Manager"],
            "correct_option": "A",
            "explanation": "Product Owner chịu trách nhiệm quản lý Product Backlog.",
            "topic": "Scrum Roles",
            "source_doc_name": "Lecture_Audit.pdf",
            "source_document_id": "invalid-id",
            "source_page_number": "3",
        },
    ])
    parsed = QuizGenerator.parse_llm_quiz_response(llm_json)
    assert len(parsed) == 1
    assert parsed[0]["source_document_id"] == 0
    assert parsed[0]["source_page_number"] == 3
    assert parsed[0]["question_index"] == 2

    fake_chunk = SimpleNamespace(
        document_id=77,
        page_number=4,
        chunk_index=0,
        content=(
            "Product Owner prioritizes Product Backlog items clearly for every Sprint cycle.\n"
            "Scrum Master facilitates Sprint retrospectives and clears team impediments quickly.\n"
            "Development Team builds tested shippable increments within each two-week Sprint.\n"
            "Sprint Review gathers stakeholder feedback on the working increment."
        ),
        document=SimpleNamespace(file_name="Spec.pdf"),
    )
    monkeypatch.setattr(QuizGenerator, "_call_configured_llm", classmethod(lambda cls, prompt: llm_json))
    generated = QuizGenerator.generate_questions_from_chunks(chunks=[fake_chunk], num_questions=2, difficulty="mixed")
    assert len(generated) == 2
    assert all(q["source_document_id"] == 77 for q in generated)
    assert generated[0]["source_page_number"] == 4


def test_finding_13_and_18b_no_noload_warnings_and_eval_config_removed(client):
    lec_headers, course_id, _, _ = _setup_course_with_pdf(client, code="CMU-F13-18B")
    assert client.post(f"/api/v1/courses/{course_id}/chat-sessions", json={"title": "S1"}, headers=lec_headers).status_code == 201

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", SADeprecationWarning)
        q_res = client.get(f"/api/v1/courses/{course_id}/quizzes", headers=lec_headers)
        s_res = client.get(f"/api/v1/courses/{course_id}/chat-sessions", headers=lec_headers)

    assert q_res.status_code == 200
    assert s_res.status_code == 200
    assert not any("noload" in str(w.message).lower() for w in caught)

    assert client.get("/api/v1/evaluation/config", headers=lec_headers).status_code == 404
    assert client.put("/api/v1/evaluation/config", json={"top_k": 5}, headers=lec_headers).status_code == 404


def test_finding_14_mocked_http_llm_embeddings_and_study_advisor(monkeypatch):
    post_queue = []
    stream_queue = []

    class _FakeStreamRes:
        def __init__(self, status_code: int, lines):
            self.status_code = status_code
            self._lines = lines

        def iter_lines(self):
            return iter(self._lines)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class _FakeHttpxClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, headers=None, json=None):
            status_code, body = post_queue.pop(0)
            return SimpleNamespace(status_code=status_code, json=lambda: body)

        def stream(self, method, url, headers=None, json=None):
            status_code, lines = stream_queue.pop(0)
            return _FakeStreamRes(status_code, lines)

    monkeypatch.setattr(httpx, "Client", _FakeHttpxClient)

    # OpenAI chat: normal + empty choices + stream
    post_queue.extend([
        (200, {"choices": [{"message": {"content": "OpenAI reply"}}]}),
        (200, {"choices": []}),
    ])
    oai = OpenAILLMService(api_key="sk-test")
    assert oai.generate_response("sys", "user") == "OpenAI reply"
    assert oai.generate_response("sys", "user") == ""

    stream_queue.append((
        200,
        [
            'data: {"choices":[{"delta":{"content":"Hel"}}]}',
            'data: {"choices":[{"delta":{"content":"lo"}}]}',
            "data: [DONE]",
        ],
    ))
    assert "".join(oai.stream_response("sys", "user")) == "Hello"

    # Gemini chat: multi-part content + empty candidates + stream
    post_queue.extend([
        (200, {"candidates": [{"content": {"parts": [{"text": "Part 1 "}, {"text": "Part 2"}]}}]}),
        (200, {"candidates": []}),
    ])
    gem = GeminiLLMService(api_key="gm-test")
    assert gem.generate_response("sys", "user") == "Part 1 Part 2"
    assert gem.generate_response("sys", "user") == ""

    stream_queue.append((
        200,
        ['data: {"candidates":[{"content":{"parts":[{"text":"Gem "},{"text":"SSE"}]}}]}'],
    ))
    assert "".join(gem.stream_response("sys", "user")) == "Gem SSE"

    # OpenAI embeddings sorts out-of-order batch items by index
    post_queue.append((200, {"data": [{"index": 1, "embedding": [0.2, 0.8]}, {"index": 0, "embedding": [0.9, 0.1]}]}))
    embedder = OpenAIEmbeddingService(api_key="sk-test")
    assert embedder.embed_documents(["first", "second"]) == [[0.9, 0.1], [0.2, 0.8]]

    # StudyAdvisorService._try_llm_enrichment parses fenced JSON cleanly
    enrichment_json = json.dumps({
        "overall_summary": "Cần ôn lại Scrum Roles.",
        "topic_tips": {"Scrum Roles": "Đọc kỹ trang 1 về Product Owner."},
        "next_steps": ["Xem lại trang 1"],
    })
    monkeypatch.setattr(advisor_mod, "call_configured_llm", lambda **kwargs: f"```json\n{enrichment_json}\n```")
    parsed_advice = StudyAdvisorService._try_llm_enrichment(
        score=14,
        total=20,
        score_10=7.0,
        weak_stats=[{"topic": "Scrum Roles", "wrong_count": 2}],
    )
    assert parsed_advice["overall_summary"] == "Cần ôn lại Scrum Roles."


def test_finding_15_evaluator_inline_citation_regex():
    chunk = RetrievedChunk(
        document_id=1,
        doc_name="Notes.pdf",
        page_number=2,
        chunk_index=0,
        text="Valid grounded lecture sentence.",
        similarity_score=0.92,
        token_count=5,
    )

    class _StubRetriever:
        def retrieve(self, **kwargs):
            return [chunk]

    class _StubGenerator:
        def __init__(self, text_response: str):
            self._text_response = text_response

        def generate(self, query, chunks):
            return {
                "text": self._text_response,
                "citations": [
                    {
                        "index": 1,
                        "document_id": 1,
                        "document_name": "Notes.pdf",
                        "page_number": 2,
                        "chunk_index": 0,
                        "snippet": "Valid grounded lecture sentence.",
                        "similarity_score": 0.92,
                    }
                ],
                "has_insufficient_info": False,
            }

    dataset = [{"question_id": "q1", "question_text": "What is noted?", "expected_source_doc": "Notes.pdf", "expected_page_number": 2}]

    good_report = BenchmarkEvaluator(
        retriever=_StubRetriever(),
        generator=_StubGenerator("Theo arr[0] nam [2024], noi dung o [1]."),
    ).run_benchmark(dataset, course_id=1)
    assert good_report.citation_accuracy == 100.0

    bad_report = BenchmarkEvaluator(
        retriever=_StubRetriever(),
        generator=_StubGenerator("Theo [9]."),
    ).run_benchmark(dataset, course_id=1)
    assert bad_report.citation_accuracy == 0.0


def test_finding_19_unsupported_embedding_provider_raises(monkeypatch):
    monkeypatch.setattr(settings, "EMBEDDING_PROVIDER", "gemini")
    with pytest.raises(ValueError, match="Unsupported EMBEDDING_PROVIDER"):
        get_embedding_service()
