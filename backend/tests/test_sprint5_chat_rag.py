import os
import time
import json
import pytest
from fastapi.testclient import TestClient

from app.rag.prompt_builder import INSUFFICIENT_INFO_MESSAGE


@pytest.fixture
def auth_context(client: TestClient):
    # 1. Login Lecturer & create course with document
    lec_res = client.post("/api/v1/auth/login", json={
        "email": "lecturer1@duytan.edu.vn",
        "password": "Password@123"
    })
    assert lec_res.status_code == 200
    lec_token = lec_res.json()["access_token"]
    lec_headers = {"Authorization": f"Bearer {lec_token}"}

    course_res = client.post("/api/v1/courses/", json={
        "course_code": "CMU-S5-TEST",
        "title": "Kỹ thuật phần mềm & RAG Sprint 5",
        "description": "Môn học kiểm thử Sprint 5 RAG Chat",
    }, headers=lec_headers)
    assert course_res.status_code == 201
    course_data = course_res.json()
    course_id = course_data["id"]
    enroll_code = course_data["enrollment_code"]

    # Upload PDF
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(pdf_path, "rb") as f:
        upload_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
            data={"title": "Giáo trình Yêu cầu CMU-SE 450"},
            headers=lec_headers,
        )
    assert upload_res.status_code == 201

    # 2. Login Student & enroll
    stu_res = client.post("/api/v1/auth/login", json={
        "email": "student1@duytan.edu.vn",
        "password": "Password@123"
    })
    assert stu_res.status_code == 200
    stu_token = stu_res.json()["access_token"]
    stu_headers = {"Authorization": f"Bearer {stu_token}"}
    client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)

    return {
        "course_id": course_id,
        "student_token": stu_token,
        "student_headers": stu_headers,
        "lecturer_headers": lec_headers,
    }


def test_chat_session_crud(client: TestClient, auth_context: dict):
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]

    # 1. Create chat session
    res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Thảo luận về Agile và Scrum"},
        headers=headers,
    )
    assert res.status_code == 201
    session_data = res.json()
    assert session_data["title"] == "Thảo luận về Agile và Scrum"
    session_id = session_data["id"]

    # 2. List sessions
    res = client.get(f"/api/v1/courses/{course_id}/chat-sessions", headers=headers)
    assert res.status_code == 200
    sessions = res.json()
    assert any(s["id"] == session_id for s in sessions)

    # 3. Update session title (Task 5.2 CRUD)
    res = client.patch(
        f"/api/v1/chat-sessions/{session_id}",
        json={"title": "Agile Scrum Master Review"},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Agile Scrum Master Review"

    # 4. Get session messages
    res = client.get(f"/api/v1/chat-sessions/{session_id}/messages", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) == 0

    # 5. Delete session
    res = client.delete(f"/api/v1/chat-sessions/{session_id}", headers=headers)
    assert res.status_code == 200

    # Verify deleted
    res = client.get(f"/api/v1/chat-sessions/{session_id}/messages", headers=headers)
    assert res.status_code == 404


def test_rag_query_with_grounded_citations(client: TestClient, auth_context: dict):
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]

    create_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Hỏi đáp Yêu cầu phần mềm"},
        headers=headers,
    )
    session_id = create_res.json()["id"]

    # Ask grounded query from ingested PDF
    res = client.post(
        f"/api/v1/chat-sessions/{session_id}/query",
        json={"query": "Product Owner và Scrum Master có vai trò gì trong Scrum?", "top_k": 4},
        headers=headers,
    )
    assert res.status_code == 200
    data = res.json()
    assert data["role"] == "assistant"
    assert data["has_insufficient_info"] is False
    assert len(data["content"]) > 20
    assert len(data["citations"]) >= 1

    first_citation = data["citations"][0]
    assert "Software_Engineering_Requirements_CMU.pdf" in first_citation["document_name"]
    assert first_citation["page_number"] in [1, 2, 3, 4, 5]
    assert len(first_citation["snippet"]) > 10


def test_rag_unanswerable_trap_detection(client: TestClient, auth_context: dict):
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]

    create_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Test Ranh giới tri thức"},
        headers=headers,
    )
    session_id = create_res.json()["id"]

    # Ask out-of-domain questions (anti-hallucination guard)
    trap_queries = [
        "Công thức tính điện trở tương đương của đoạn mạch nối tiếp trong vật lý là gì?",
        "Thủ đô của nước Pháp là thành phố nào?",
        "Giá cổ phiếu Apple hôm nay biến động ra sao?",
    ]

    for query in trap_queries:
        res = client.post(
            f"/api/v1/chat-sessions/{session_id}/query",
            json={"query": query, "top_k": 4},
            headers=headers,
        )
        assert res.status_code == 200
        data = res.json()
        assert data["has_insufficient_info"] is True
        assert data["content"] == INSUFFICIENT_INFO_MESSAGE
        assert len(data["citations"]) == 0


def test_sse_streaming_query(client: TestClient, auth_context: dict):
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]

    create_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Test SSE Streaming"},
        headers=headers,
    )
    session_id = create_res.json()["id"]

    # Stream query
    res = client.post(
        f"/api/v1/chat-sessions/{session_id}/query/stream",
        json={"query": "Định nghĩa yêu cầu chức năng là gì?", "top_k": 4},
        headers=headers,
    )
    assert res.status_code == 200
    assert "text/event-stream" in res.headers["content-type"]

    body = res.text
    assert "event: start" in body
    assert "event: token" in body
    assert "event: done" in body

    # Parse done event payload
    done_lines = [l for l in body.split("\n") if l.startswith("data:")]
    assert len(done_lines) > 2
    final_data = json.loads(done_lines[-1].replace("data:", "").strip())
    assert final_data["role"] == "assistant"
    assert len(final_data["content"]) > 10
    assert len(final_data["citations"]) >= 1


def test_concurrent_chat_load_and_latency(client: TestClient, auth_context: dict):
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]

    create_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Throughput & Latency Session"},
        headers=headers,
    )
    session_id = create_res.json()["id"]

    queries = [
        "Product Owner có nhiệm vụ gì?",
        "Scrum Master hỗ trợ nhóm thế nào?",
        "Thời gian một Sprint kéo dài bao lâu?",
        "Daily Scrum diễn ra trong bao nhiêu phút?",
        "Sprint Retrospective có mục đích gì?",
    ]

    latencies = []
    for q in queries:
        t0 = time.perf_counter()
        res = client.post(
            f"/api/v1/chat-sessions/{session_id}/query",
            json={"query": q, "top_k": 4},
            headers=headers,
        )
        dt_ms = (time.perf_counter() - t0) * 1000
        latencies.append(dt_ms)
        assert res.status_code == 200
        data = res.json()
        assert data["role"] == "assistant"
        assert len(data["content"]) > 0

    avg_latency = sum(latencies) / len(latencies)
    assert avg_latency < 500  # Capstone target < 4000ms


def test_citation_snippet_untruncated_and_full_page_endpoint(client: TestClient, auth_context: dict):
    from app.rag.generator import GroundedAnswerGenerator
    from app.rag.retriever import RetrievedChunk

    # 1. Verify citation snippet is NOT truncated at 300 characters when chunk > 300 chars
    long_text = (
        "Scrum là một khung làm việc Agile giúp nhóm phát triển sản phẩm phức tạp theo từng phân đoạn ngắn. "
        * 6
    ).strip()
    assert len(long_text) > 350

    gen = GroundedAnswerGenerator()
    chunk = RetrievedChunk(
        text=long_text,
        doc_name="Software_Engineering_Requirements_CMU.pdf",
        document_id=1,
        page_number=2,
        chunk_index=0,
        similarity_score=0.92,
        token_count=len(long_text.split()),
    )
    res = gen.generate(query="Scrum là gì?", chunks=[chunk])
    assert len(res["citations"]) == 1
    assert res["citations"][0]["snippet"] == long_text
    assert not res["citations"][0]["snippet"].endswith("...")

    # 2. Verify GET /api/v1/documents/{doc_id}/pages/{page_number} returns full untruncated page text
    course_id = auth_context["course_id"]
    headers = auth_context["student_headers"]
    docs_res = client.get(f"/api/v1/courses/{course_id}/documents", headers=headers)
    assert docs_res.status_code == 200
    doc_id = docs_res.json()[0]["id"]

    page_res = client.get(f"/api/v1/documents/{doc_id}/pages/2", headers=headers)
    assert page_res.status_code == 200
    page_data = page_res.json()
    assert page_data["document_id"] == doc_id
    assert page_data["page_number"] == 2
    assert page_data["total_pages"] == 5
    assert page_data["char_count"] == len(page_data["full_text"])
    assert page_data["char_count"] > 300
    assert page_data["source"] == "pdf"

    # 3. Verify 404 when page_number is out of range
    oob_res = client.get(f"/api/v1/documents/{doc_id}/pages/99", headers=headers)
    assert oob_res.status_code == 404

    # 4. Verify 403 for unenrolled student
    client.post(
        "/api/v1/auth/register-student",
        json={
            "full_name": "Sinh viên Ngoài Lớp",
            "email": "unenrolled_p5@duytan.edu.vn",
            "password": "Password@123",
            "mssv": "29211199999",
        },
    )
    other_login = client.post(
        "/api/v1/auth/login",
        json={"email": "unenrolled_p5@duytan.edu.vn", "password": "Password@123"},
    )
    assert other_login.status_code == 200
    other_headers = {"Authorization": f"Bearer {other_login.json()['access_token']}"}
    forbidden_res = client.get(f"/api/v1/documents/{doc_id}/pages/2", headers=other_headers)
    assert forbidden_res.status_code == 403
