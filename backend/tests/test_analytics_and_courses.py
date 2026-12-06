import io
import os
import fitz  # PyMuPDF
import pytest

from app.config import settings
from app.models.chat import ChatSession, ChatMessage
from app.models.course import Course, CourseEnrollment
from app.models.document import Document, DocumentChunk
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt, QuizAttemptAnswer
from app.rag.vector_store import get_vector_store


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _register_and_login(client, email: str, full_name: str, role_name: str = "STUDENT") -> dict:
    normalized_role = (role_name or "STUDENT").strip().upper()
    if normalized_role == "STUDENT":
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
    else:
        adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
        reg = client.post(
            "/api/v1/admin/users",
            json={
                "email": email,
                "full_name": full_name,
                "password": "Password@123",
                "role": normalized_role,
            },
            headers=adm_headers,
        )
        assert reg.status_code == 201
    return _auth_headers(client, email, "Password@123")


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(fitz.Rect(40, 40, 550, 780), text, fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def test_analytics_empty_course_and_rbac(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    outsider_headers = _register_and_login(client, "ana_outsider@duytan.edu.vn", "Ana Outsider", "STUDENT")
    other_lec_headers = _register_and_login(client, "ana_other_lec@duytan.edu.vn", "Other Lec", "LECTURER")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-ANA-EMPTY", "title": "Empty Analytics Course"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    # Unauthenticated -> 401
    assert client.get(f"/api/v1/courses/{course_id}/analytics").status_code == 401
    # Unenrolled student & non-creator lecturer -> 403
    assert client.get(f"/api/v1/courses/{course_id}/analytics", headers=outsider_headers).status_code == 403
    assert client.get(f"/api/v1/courses/{course_id}/analytics", headers=other_lec_headers).status_code == 403
    # Non-existent course -> 404
    assert client.get("/api/v1/courses/999999/analytics", headers=lec_headers).status_code == 404

    # Empty course class-wide analytics (Lecturer & Admin)
    for headers in (lec_headers, adm_headers):
        res = client.get(f"/api/v1/courses/{course_id}/analytics", headers=headers)
        assert res.status_code == 200
        data = res.json()
        assert data["scope"] == "class"
        assert data["course_id"] == course_id
        assert data["overview"] == {
            "total_students": 0,
            "total_documents": 0,
            "indexed_documents": 0,
            "total_chunks": 0,
            "total_quizzes": 0,
            "total_attempts": 0,
            "avg_score_10": 0.0,
            "pass_rate_pct": 0.0,
            "total_chat_sessions": 0,
            "total_chat_messages": 0,
        }
        assert len(data["grade_distribution"]) == 4
        assert all(bucket["count"] == 0 for bucket in data["grade_distribution"])
        assert data["top_weak_topics"] == []
        assert data["recent_attempts_trend"] == []
        assert data["student_progress"] == []

    # Enroll student1 -> personal analytics on empty course
    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers).status_code == 200
    stu_res = client.get(f"/api/v1/courses/{course_id}/analytics", headers=stu_headers)
    assert stu_res.status_code == 200
    stu_data = stu_res.json()
    assert stu_data["scope"] == "personal"
    assert stu_data["overview"]["total_students"] == 1
    assert stu_data["overview"]["total_attempts"] == 0
    assert stu_data["overview"]["avg_score_10"] == 0.0


def test_analytics_class_wide_vs_personal_scope_and_score_stats(client, db_session):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu1_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    stu2_headers = _register_and_login(client, "ana_stu2@duytan.edu.vn", "Student Two", "STUDENT")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-ANA-SCOPE", "title": "Scoped Analytics Course"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    try:
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu1_headers).status_code == 200
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu2_headers).status_code == 200

        pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
        with open(pdf_path, "rb") as f:
            up_res = client.post(
                f"/api/v1/courses/{course_id}/documents",
                files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
                headers=lec_headers,
            )
        assert up_res.status_code == 201

        # Create 4-question quiz
        q_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Analytics Stats Quiz", "num_questions": 4},
            headers=lec_headers,
        )
        assert q_res.status_code == 201
        quiz_id = q_res.json()["id"]

        db_questions = (
            db_session.query(QuizQuestion)
            .filter(QuizQuestion.quiz_id == quiz_id)
            .order_by(QuizQuestion.question_index.asc())
            .all()
        )
        assert len(db_questions) == 4
        letters = ["A", "B", "C", "D"]

        # Student 1: 4/4 correct -> 10.0/10 (Xuất sắc, pass)
        stu1_answers = [{"question_id": q.id, "selected_option": q.correct_option} for q in db_questions]
        assert client.post(f"/api/v1/quizzes/{quiz_id}/submit", json={"answers": stu1_answers}, headers=stu1_headers).status_code == 200

        # Student 2: 1/4 correct -> 2.5/10 (Cần ôn tập, fail)
        stu2_answers = [
            {
                "question_id": q.id,
                "selected_option": q.correct_option if idx == 0 else [l for l in letters if l != q.correct_option][0],
            }
            for idx, q in enumerate(db_questions)
        ]
        assert client.post(f"/api/v1/quizzes/{quiz_id}/submit", json={"answers": stu2_answers}, headers=stu2_headers).status_code == 200

        # Chat engagement: Student 1 asks 1 query (2 messages), Student 2 asks 2 queries (4 messages)
        s1_id = client.post(f"/api/v1/courses/{course_id}/chat-sessions", json={"title": "S1 Chat"}, headers=stu1_headers).json()["id"]
        assert client.post(f"/api/v1/chat-sessions/{s1_id}/query", json={"query": "Scrum Master là gì?"}, headers=stu1_headers).status_code == 200

        s2_id = client.post(f"/api/v1/courses/{course_id}/chat-sessions", json={"title": "S2 Chat"}, headers=stu2_headers).json()["id"]
        assert client.post(f"/api/v1/chat-sessions/{s2_id}/query", json={"query": "Product Owner là gì?"}, headers=stu2_headers).status_code == 200
        assert client.post(f"/api/v1/chat-sessions/{s2_id}/query", json={"query": "Yêu cầu chức năng là gì?"}, headers=stu2_headers).status_code == 200

        # Student 1 personal scope -> ONLY sees Student 1 stats
        a_stu1 = client.get(f"/api/v1/courses/{course_id}/analytics", headers=stu1_headers).json()
        assert a_stu1["scope"] == "personal"
        assert a_stu1["overview"]["total_attempts"] == 1
        assert a_stu1["overview"]["avg_score_10"] == 10.0
        assert a_stu1["overview"]["pass_rate_pct"] == 100.0
        assert a_stu1["overview"]["total_chat_sessions"] == 1
        assert a_stu1["overview"]["total_chat_messages"] == 2
        assert a_stu1["top_weak_topics"] == []
        assert len(a_stu1["student_progress"]) == 1
        assert a_stu1["student_progress"][0]["avg_score_10"] == 10.0

        # Student 2 personal scope -> ONLY sees Student 2 stats
        a_stu2 = client.get(f"/api/v1/courses/{course_id}/analytics", headers=stu2_headers).json()
        assert a_stu2["scope"] == "personal"
        assert a_stu2["overview"]["total_attempts"] == 1
        assert a_stu2["overview"]["avg_score_10"] == 2.5
        assert a_stu2["overview"]["pass_rate_pct"] == 0.0
        assert a_stu2["overview"]["total_chat_sessions"] == 1
        assert a_stu2["overview"]["total_chat_messages"] == 4
        assert len(a_stu2["top_weak_topics"]) >= 1
        assert len(a_stu2["student_progress"]) == 1

        # Lecturer & Admin class-wide scope -> sees aggregated stats across BOTH students
        for hdrs in (lec_headers, adm_headers):
            a_cls = client.get(f"/api/v1/courses/{course_id}/analytics", headers=hdrs).json()
            assert a_cls["scope"] == "class"
            assert a_cls["overview"]["total_students"] == 2
            assert a_cls["overview"]["total_documents"] == 1
            assert a_cls["overview"]["indexed_documents"] == 1
            assert a_cls["overview"]["total_quizzes"] == 1
            assert a_cls["overview"]["total_attempts"] == 2
            assert a_cls["overview"]["avg_score_10"] == 6.25
            assert a_cls["overview"]["pass_rate_pct"] == 50.0
            assert a_cls["overview"]["total_chat_sessions"] == 2
            assert a_cls["overview"]["total_chat_messages"] == 6

            dist = {b["label"]: b["count"] for b in a_cls["grade_distribution"]}
            assert dist["Xuất sắc (8.5–10)"] == 1
            assert dist["Khá (7.0–8.4)"] == 0
            assert dist["Trung bình (5.0–6.9)"] == 0
            assert dist["Cần ôn tập (< 5.0)"] == 1

            assert len(a_cls["student_progress"]) == 2
            assert a_cls["student_progress"][0]["avg_score_10"] == 10.0
            assert a_cls["student_progress"][1]["avg_score_10"] == 2.5
            assert len(a_cls["recent_attempts_trend"]) == 2
            assert len(a_cls["top_weak_topics"]) >= 1
            assert all(t["wrong_count"] > 0 and t["error_rate_pct"] > 0 for t in a_cls["top_weak_topics"])
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_course_delete_cascading_cleanup_and_cross_course_isolation(client, db_session):
    lec1_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    lec2_headers = _register_and_login(client, "crs_lec2@duytan.edu.vn", "Lecturer Two", "LECTURER")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    outsider_headers = _register_and_login(client, "crs_outsider@duytan.edu.vn", "Outsider", "STUDENT")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")

    c1_res = client.post("/api/v1/courses/", json={"course_code": "CMU-DEL-1", "title": "Course To Delete"}, headers=lec1_headers)
    c2_res = client.post("/api/v1/courses/", json={"course_code": "CMU-KEEP-2", "title": "Course To Keep"}, headers=lec2_headers)
    assert c1_res.status_code == 201 and c2_res.status_code == 201
    c1_id, c1_code = c1_res.json()["id"], c1_res.json()["enrollment_code"]
    c2_id, c2_code = c2_res.json()["id"], c2_res.json()["enrollment_code"]

    try:
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": c1_code}, headers=stu_headers).status_code == 200
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": c2_code}, headers=stu_headers).status_code == 200

        # Populate Course 1: Document + Chat + Quiz + Attempt
        pdf1 = _make_pdf_bytes(
            "Course 1 Architecture: Layered architecture separates presentation, business, and persistence layers cleanly."
        )
        up1 = client.post(
            f"/api/v1/courses/{c1_id}/documents",
            files={"file": ("Course1_Arch.pdf", io.BytesIO(pdf1), "application/pdf")},
            headers=lec1_headers,
        )
        assert up1.status_code == 201

        s1_id = client.post(f"/api/v1/courses/{c1_id}/chat-sessions", json={"title": "Del Session"}, headers=stu_headers).json()["id"]
        assert client.post(f"/api/v1/chat-sessions/{s1_id}/query", json={"query": "Layered architecture là gì?"}, headers=stu_headers).status_code == 200

        q1 = client.post(f"/api/v1/courses/{c1_id}/quizzes/generate", json={"title": "Del Quiz", "num_questions": 2}, headers=lec1_headers)
        assert q1.status_code == 201
        q1_id = q1.json()["id"]
        assert client.post(f"/api/v1/quizzes/{q1_id}/submit", json={"answers": [0, 1]}, headers=stu_headers).status_code == 200

        # Populate Course 2: Document (must survive Course 1 deletion!)
        pdf2 = _make_pdf_bytes(
            "Course 2 Cryptography: Public key infrastructure uses asymmetric encryption and digital signatures."
        )
        up2 = client.post(
            f"/api/v1/courses/{c2_id}/documents",
            files={"file": ("Course2_Crypto.pdf", io.BytesIO(pdf2), "application/pdf")},
            headers=lec2_headers,
        )
        assert up2.status_code == 201

        # Cross-course visibility checks
        lec1_courses = {c["id"] for c in client.get("/api/v1/courses/", headers=lec1_headers).json()}
        lec2_courses = {c["id"] for c in client.get("/api/v1/courses/", headers=lec2_headers).json()}
        adm_courses = {c["id"] for c in client.get("/api/v1/courses/", headers=adm_headers).json()}
        assert c1_id in lec1_courses and c2_id not in lec1_courses
        assert c2_id in lec2_courses and c1_id not in lec2_courses
        assert c1_id in adm_courses and c2_id in adm_courses

        # Cross-course access blocked for outsider & other lecturer
        assert client.get(f"/api/v1/courses/{c1_id}", headers=outsider_headers).status_code == 403
        assert client.get(f"/api/v1/courses/{c1_id}", headers=lec2_headers).status_code == 403
        assert client.get(f"/api/v1/courses/{c1_id}/students", headers=outsider_headers).status_code == 403
        assert client.get(f"/api/v1/courses/{c1_id}/students", headers=stu_headers).status_code == 403
        assert client.get(f"/api/v1/courses/{c1_id}/students", headers=lec2_headers).status_code == 403
        assert client.get("/api/v1/courses/999999/students", headers=lec1_headers).status_code == 404

        # Lecturer 1 and Admin can list students of Course 1
        assert len(client.get(f"/api/v1/courses/{c1_id}/students", headers=lec1_headers).json()) == 1
        assert len(client.get(f"/api/v1/courses/{c1_id}/students", headers=adm_headers).json()) == 1

        # Delete RBAC: Student -> 403, Lecturer 2 -> 403, Non-existent -> 404
        assert client.delete(f"/api/v1/courses/{c1_id}", headers=stu_headers).status_code == 403
        assert client.delete(f"/api/v1/courses/{c1_id}", headers=lec2_headers).status_code == 403
        assert client.delete("/api/v1/courses/999999", headers=lec1_headers).status_code == 404

        c1_dir = os.path.join(settings.UPLOAD_DIR, f"course_{c1_id}")
        assert os.path.exists(c1_dir)
        assert get_vector_store().count_course_chunks(course_id=c1_id) > 0
        assert get_vector_store().count_course_chunks(course_id=c2_id) > 0

        # Lecturer 1 deletes Course 1 -> 204
        del_res = client.delete(f"/api/v1/courses/{c1_id}", headers=lec1_headers)
        assert del_res.status_code == 204

        # Verify Course 1 completely purged across disk, ChromaDB, and all DB tables
        assert not os.path.exists(c1_dir)
        assert get_vector_store().count_course_chunks(course_id=c1_id) == 0
        db_session.expire_all()
        assert db_session.query(Course).filter(Course.id == c1_id).first() is None
        assert db_session.query(CourseEnrollment).filter(CourseEnrollment.course_id == c1_id).count() == 0
        assert db_session.query(Document).filter(Document.course_id == c1_id).count() == 0
        assert db_session.query(DocumentChunk).filter(DocumentChunk.course_id == c1_id).count() == 0
        assert db_session.query(ChatSession).filter(ChatSession.course_id == c1_id).count() == 0
        assert db_session.query(ChatMessage).filter(ChatMessage.session_id == s1_id).count() == 0
        assert db_session.query(Quiz).filter(Quiz.course_id == c1_id).count() == 0
        assert db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == q1_id).count() == 0
        assert db_session.query(QuizAttempt).filter(QuizAttempt.quiz_id == q1_id).count() == 0

        # Verify Course 2 remained intact
        assert client.get(f"/api/v1/courses/{c2_id}", headers=lec2_headers).status_code == 200
        assert get_vector_store().count_course_chunks(course_id=c2_id) > 0
        assert db_session.query(Document).filter(Document.course_id == c2_id).count() == 1
    finally:
        get_vector_store().delete_by_course(course_id=c1_id)
        get_vector_store().delete_by_course(course_id=c2_id)


def test_course_duplicate_code_and_enrollment_edge_cases(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")

    payload = {"course_code": "CMU-EDGE-101", "title": "Edge Case Course"}
    res1 = client.post("/api/v1/courses/", json=payload, headers=lec_headers)
    assert res1.status_code == 201
    enroll_code = res1.json()["enrollment_code"]

    # Duplicate course_code -> 400
    res_dup_code = client.post("/api/v1/courses/", json=payload, headers=lec_headers)
    assert res_dup_code.status_code == 400

    # Invalid enrollment code -> 404
    bad_enr = client.post("/api/v1/courses/enroll", json={"enrollment_code": "ZZZZZZ"}, headers=stu_headers)
    assert bad_enr.status_code == 404

    # Lowercase + whitespace enrollment code -> 200
    ok_enr = client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": f"  {enroll_code.lower()}  "},
        headers=stu_headers,
    )
    assert ok_enr.status_code == 200

    # Duplicate enrollment -> 409 Conflict
    dup_enr = client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)
    assert dup_enr.status_code == 409
    assert "đã tham gia" in dup_enr.json()["detail"]
