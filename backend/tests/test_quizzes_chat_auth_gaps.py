import io
import os
from datetime import timedelta
import pymupdf
import pytest

from app.core.security import create_refresh_token
from app.models.quiz import QuizQuestion
from app.rag.vector_store import get_vector_store


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _register_and_login(client, email: str, full_name: str, role_name: str = "STUDENT") -> tuple[str, dict]:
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
    return reg.json()["id"], _auth_headers(client, email, "Password@123")


def _make_long_pdf_bytes() -> bytes:
    """Create a PDF whose page produces chunks strictly longer than 300 characters."""
    long_paragraph = (
        "Agile Scrum emphasizes iterative incremental software delivery where the Product Owner prioritizes "
        "the Product Backlog, the Scrum Master facilitates ceremonies and removes organizational impediments, "
        "and the cross-functional Development Team delivers a potentially shippable Increment at the end of "
        "every time-boxed Sprint while ensuring strict requirements traceability and automated quality gates."
    )
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(pymupdf.Rect(40, 40, 550, 780), long_paragraph, fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def test_quiz_put_delete_rbac_and_cross_student_attempt_isolation(client, db_session):
    lec1_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu1_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    _, stu2_headers = _register_and_login(client, "quiz_stu2@duytan.edu.vn", "Quiz Student 2", "STUDENT")
    _, outsider_headers = _register_and_login(client, "quiz_outsider@duytan.edu.vn", "Quiz Outsider", "STUDENT")
    _, lec2_headers = _register_and_login(client, "quiz_lec2@duytan.edu.vn", "Quiz Lec 2", "LECTURER")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-QUIZ-RBAC", "title": "Quiz RBAC & Isolation"},
        headers=lec1_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    try:
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu1_headers).status_code == 200
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu2_headers).status_code == 200

        pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
        with open(pdf_path, "rb") as f:
            assert (
                client.post(
                    f"/api/v1/courses/{course_id}/documents",
                    files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
                    headers=lec1_headers,
                ).status_code
                == 201
            )

        q_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Lecturer Official Quiz", "num_questions": 3},
            headers=lec1_headers,
        )
        assert q_res.status_code == 201
        quiz_id = q_res.json()["id"]

        # PUT /quizzes/{quiz_id} RBAC
        assert client.put(f"/api/v1/quizzes/{quiz_id}", json={"title": "Student Hack"}, headers=stu1_headers).status_code == 403
        assert client.put(f"/api/v1/quizzes/{quiz_id}", json={"title": "Other Lec Hack"}, headers=lec2_headers).status_code == 403
        assert client.put("/api/v1/quizzes/999999", json={"title": "Missing"}, headers=lec1_headers).status_code == 404

        lec_put = client.put(f"/api/v1/quizzes/{quiz_id}", json={"title": "Updated by Lec"}, headers=lec1_headers)
        assert lec_put.status_code == 200
        assert lec_put.json()["title"] == "Updated by Lec"

        adm_put = client.put(f"/api/v1/quizzes/{quiz_id}", json={"title": "Updated by Admin"}, headers=adm_headers)
        assert adm_put.status_code == 200
        assert adm_put.json()["title"] == "Updated by Admin"

        # Student 1 & Student 2 both submit attempts
        questions = db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_id).all()
        sub1 = client.post(
            f"/api/v1/quizzes/{quiz_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": q.correct_option} for q in questions]},
            headers=stu1_headers,
        )
        sub2 = client.post(
            f"/api/v1/quizzes/{quiz_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": None} for q in questions]},
            headers=stu2_headers,
        )
        assert sub1.status_code == 200 and sub2.status_code == 200
        att1_id = sub1.json()["attempt_id"]
        att2_id = sub2.json()["attempt_id"]

        # GET /quizzes/{quiz_id}/attempts & GET /courses/{course_id}/quiz-attempts scoping
        s1_q_atts = client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=stu1_headers)
        s2_q_atts = client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=stu2_headers)
        lec_q_atts = client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=lec1_headers)
        adm_q_atts = client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=adm_headers)
        assert s1_q_atts.status_code == 200 and [a["id"] for a in s1_q_atts.json()] == [att1_id]
        assert s2_q_atts.status_code == 200 and [a["id"] for a in s2_q_atts.json()] == [att2_id]
        assert lec_q_atts.status_code == 200 and {a["id"] for a in lec_q_atts.json()} == {att1_id, att2_id}
        assert adm_q_atts.status_code == 200 and {a["id"] for a in adm_q_atts.json()} == {att1_id, att2_id}
        assert client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=outsider_headers).status_code == 403

        s1_c_atts = client.get(f"/api/v1/courses/{course_id}/quiz-attempts", headers=stu1_headers)
        lec_c_atts = client.get(f"/api/v1/courses/{course_id}/quiz-attempts", headers=lec1_headers)
        assert s1_c_atts.status_code == 200 and [a["id"] for a in s1_c_atts.json()] == [att1_id]
        assert lec_c_atts.status_code == 200 and {a["id"] for a in lec_c_atts.json()} == {att1_id, att2_id}
        assert client.get(f"/api/v1/courses/{course_id}/quiz-attempts", headers=outsider_headers).status_code == 403

        # GET /quiz-attempts/{attempt_id} cross-student isolation
        assert client.get(f"/api/v1/quiz-attempts/{att1_id}", headers=stu1_headers).status_code == 200
        assert client.get(f"/api/v1/quiz-attempts/{att1_id}", headers=stu2_headers).status_code == 403
        assert client.get(f"/api/v1/quiz-attempts/{att2_id}", headers=stu1_headers).status_code == 403
        assert client.get(f"/api/v1/quiz-attempts/{att1_id}", headers=outsider_headers).status_code == 403
        assert client.get(f"/api/v1/quiz-attempts/{att1_id}", headers=lec1_headers).status_code == 200
        assert client.get(f"/api/v1/quiz-attempts/{att1_id}", headers=adm_headers).status_code == 200
        assert client.get("/api/v1/quiz-attempts/nonexistent-attempt", headers=lec1_headers).status_code == 404

        # DELETE /quizzes/{quiz_id} RBAC on lecturer-created quiz
        assert client.delete(f"/api/v1/quizzes/{quiz_id}", headers=stu1_headers).status_code == 403
        assert client.delete(f"/api/v1/quizzes/{quiz_id}", headers=lec2_headers).status_code == 403
        assert client.delete("/api/v1/quizzes/999999", headers=lec1_headers).status_code == 404
        assert client.delete(f"/api/v1/quizzes/{quiz_id}", headers=lec1_headers).status_code == 200
        assert client.get(f"/api/v1/quizzes/{quiz_id}", headers=lec1_headers).status_code == 404

        # Student CAN delete their own generated practice quiz, while Lecturer/Admin can delete any quiz in course
        stu_q_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Student Own Practice Quiz", "num_questions": 2},
            headers=stu1_headers,
        )
        assert stu_q_res.status_code == 201
        stu_q_id = stu_q_res.json()["id"]
        assert client.delete(f"/api/v1/quizzes/{stu_q_id}", headers=stu2_headers).status_code == 403
        assert client.delete(f"/api/v1/quizzes/{stu_q_id}", headers=stu1_headers).status_code == 200
        assert client.get(f"/api/v1/quizzes/{stu_q_id}", headers=stu1_headers).status_code == 404

        # Admin can also delete a lecturer's quiz
        q2_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Admin Delete Target", "num_questions": 2},
            headers=lec1_headers,
        )
        assert q2_res.status_code == 201
        assert client.delete(f"/api/v1/quizzes/{q2_res.json()['id']}", headers=adm_headers).status_code == 200
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_rag_chat_cross_user_isolation_no_sources_and_untruncated_citations(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu1_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    _, stu2_headers = _register_and_login(client, "chat_stu2@duytan.edu.vn", "Chat Student 2", "STUDENT")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-CHAT-GAP", "title": "Chat Isolation & Citations"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    try:
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu1_headers).status_code == 200
        assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu2_headers).status_code == 200

        up_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Long_Scrum_Notes.pdf", io.BytesIO(_make_long_pdf_bytes()), "application/pdf")},
            headers=lec_headers,
        )
        assert up_res.status_code == 201
        doc_id = up_res.json()["id"]

        # Student 1 creates a session
        s1_res = client.post(
            f"/api/v1/courses/{course_id}/chat-sessions",
            json={"title": "Private Session"},
            headers=stu1_headers,
        )
        assert s1_res.status_code == 201
        s1_id = s1_res.json()["id"]

        # Cross-user session isolation (another enrolled student + lecturer)
        stu2_sessions = client.get(f"/api/v1/courses/{course_id}/chat-sessions", headers=stu2_headers).json()
        assert all(s["id"] != s1_id for s in stu2_sessions)

        for unauthorized_headers in (stu2_headers, lec_headers):
            assert client.get(f"/api/v1/chat-sessions/{s1_id}/messages", headers=unauthorized_headers).status_code == 403
            assert client.patch(f"/api/v1/chat-sessions/{s1_id}", json={"title": "Hijacked"}, headers=unauthorized_headers).status_code == 403
            assert (
                client.post(
                    f"/api/v1/chat-sessions/{s1_id}/query",
                    json={"query": "What is Scrum Master?"},
                    headers=unauthorized_headers,
                ).status_code
                == 403
            )
            assert (
                client.post(
                    f"/api/v1/chat-sessions/{s1_id}/query/stream",
                    json={"query": "What is Scrum Master?"},
                    headers=unauthorized_headers,
                ).status_code
                == 403
            )
            assert client.delete(f"/api/v1/chat-sessions/{s1_id}", headers=unauthorized_headers).status_code == 403

        # Admin can inspect messages
        assert client.get(f"/api/v1/chat-sessions/{s1_id}/messages", headers=adm_headers).status_code == 200

        # selected_document_ids=[] -> 400 NO_SOURCES_SELECTED (both query & stream)
        no_src_q = client.post(
            f"/api/v1/chat-sessions/{s1_id}/query",
            json={"query": "What is Scrum Master?", "selected_document_ids": []},
            headers=stu1_headers,
        )
        assert no_src_q.status_code == 400
        assert no_src_q.json()["detail"]["error_code"] == "NO_SOURCES_SELECTED"

        no_src_stream = client.post(
            f"/api/v1/chat-sessions/{s1_id}/query/stream",
            json={"query": "What is Scrum Master?", "selected_document_ids": []},
            headers=stu1_headers,
        )
        assert no_src_stream.status_code == 400
        assert no_src_stream.json()["detail"]["error_code"] == "NO_SOURCES_SELECTED"

        # Full API query returns untruncated citation snippet (> 300 chars) + complete metadata
        rag_res = client.post(
            f"/api/v1/chat-sessions/{s1_id}/query",
            json={"query": "What does the Scrum Master and Product Owner do?", "selected_document_ids": [doc_id]},
            headers=stu1_headers,
        )
        assert rag_res.status_code == 200
        msg = rag_res.json()
        assert msg["has_insufficient_info"] is False
        assert len(msg["citations"]) >= 1
        cit = msg["citations"][0]
        assert cit["document_id"] == doc_id
        assert cit["document_name"] == "Long_Scrum_Notes.pdf"
        assert cit["page_number"] == 1
        assert cit["chunk_index"] == 0
        assert cit["similarity_score"] > 0.0
        assert len(cit["snippet"]) > 300
        assert not cit["snippet"].endswith("...")
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_auth_inactive_user_refresh_and_registration_edge_cases(client):
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")

    # 1. Invalid role_name on /register -> 400
    bad_role_reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "badrole@duytan.edu.vn",
            "full_name": "Bad Role",
            "password": "Password@123",
            "role_name": "SUPERUSER",
        },
    )
    assert bad_role_reg.status_code == 400

    # 2. /register-student validation (invalid MSSV, success + auto-enroll, duplicate email)
    bad_mssv = client.post(
        "/api/v1/auth/register-student",
        json={
            "email": "bad_mssv@duytan.edu.vn",
            "full_name": "Bad MSSV",
            "mssv": "1234567890",
            "password": "Password@123",
        },
    )
    assert bad_mssv.status_code == 400

    stu_reg_payload = {
        "email": "dtu_k28@duytan.edu.vn",
        "full_name": "DTU K28 Student",
        "mssv": "28211101234",
        "password": "Password@123",
        "enrollment_code": "SS450A",
    }
    ok_stu_reg = client.post("/api/v1/auth/register-student", json=stu_reg_payload)
    assert ok_stu_reg.status_code == 201
    user_id = ok_stu_reg.json()["id"]

    dup_stu_reg = client.post("/api/v1/auth/register-student", json=stu_reg_payload)
    assert dup_stu_reg.status_code == 400

    # 3. Login & capture tokens; verify auto-enrollment worked
    login_data = client.post(
        "/api/v1/auth/login",
        json={"email": "dtu_k28@duytan.edu.vn", "password": "Password@123"},
    ).json()
    access_tok = login_data["access_token"]
    refresh_tok = login_data["refresh_token"]
    user_headers = {"Authorization": f"Bearer {access_tok}"}
    courses_res = client.get("/api/v1/courses/", headers=user_headers)
    assert courses_res.status_code == 200
    assert any(c["enrollment_code"] == "SS450A" for c in courses_res.json())

    # 4. Invalid refresh token scenarios -> 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": "not.a.valid.jwt"}).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": access_tok}).status_code == 401
    expired_refresh = create_refresh_token(subject=user_id, role="STUDENT", expires_delta=timedelta(seconds=-10))
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": expired_refresh}).status_code == 401
    # Refresh token used as Bearer access token -> 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh_tok}"}).status_code == 401

    # 5. Deactivate user -> existing JWT blocked on protected routes (403), login blocked (403), refresh blocked (401)
    deact = client.put(f"/api/v1/admin/users/{user_id}/status", json={"is_active": False}, headers=adm_headers)
    assert deact.status_code == 200
    assert client.get("/api/v1/auth/me", headers=user_headers).status_code == 403
    assert client.get("/api/v1/courses/", headers=user_headers).status_code == 403
    assert client.post("/api/v1/auth/login", json={"email": "dtu_k28@duytan.edu.vn", "password": "Password@123"}).status_code == 403
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_tok}).status_code == 401


def test_admin_users_filters_rbac_and_not_found(client, db_session):
    from app.models.role import Role

    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")

    # Query filters
    filtered = client.get("/api/v1/admin/users?role=STUDENT&search=student1", headers=adm_headers)
    assert filtered.status_code == 200
    users = filtered.json()
    assert len(users) == 1
    assert users[0]["email"] == "student1@duytan.edu.vn"
    target_id = users[0]["id"]
    orig_role = users[0]["role"]["name"]

    # Invalid role update rejected (400), no bogus Role row inserted, original role unchanged
    bad_role_res = client.put(
        f"/api/v1/admin/users/{target_id}/role",
        json={"role_name": "INVALID_ROLE"},
        headers=adm_headers,
    )
    assert bad_role_res.status_code == 400
    assert db_session.query(Role).filter(Role.name == "INVALID_ROLE").first() is None
    user_after_bad = client.get(f"/api/v1/admin/users/{target_id}", headers=adm_headers).json()
    assert user_after_bad["role"]["name"] == orig_role

    # Case-insensitive valid role update succeeds (200), then restore
    ci_role_res = client.put(
        f"/api/v1/admin/users/{target_id}/role",
        json={"role_name": "  lecturer  "},
        headers=adm_headers,
    )
    assert ci_role_res.status_code == 200
    assert ci_role_res.json()["role"]["name"] == "LECTURER"
    restore_res = client.put(
        f"/api/v1/admin/users/{target_id}/role",
        json={"role_name": "STUDENT"},
        headers=adm_headers,
    )
    assert restore_res.status_code == 200

    # Get by ID & 404
    by_id = client.get(f"/api/v1/admin/users/{target_id}", headers=adm_headers)
    assert by_id.status_code == 200 and by_id.json()["id"] == target_id
    assert client.get("/api/v1/admin/users/nonexistent-id", headers=adm_headers).status_code == 404
    assert client.put("/api/v1/admin/users/nonexistent-id/role", json={"role_name": "LECTURER"}, headers=adm_headers).status_code == 404
    assert client.put("/api/v1/admin/users/nonexistent-id/status", json={"is_active": False}, headers=adm_headers).status_code == 404

    # Non-admin blocked from admin endpoints (403)
    for bad_headers in (stu_headers, lec_headers):
        assert client.get(f"/api/v1/admin/users/{target_id}", headers=bad_headers).status_code == 403
        assert client.put(f"/api/v1/admin/users/{target_id}/role", json={"role_name": "ADMIN"}, headers=bad_headers).status_code == 403
        assert client.put(f"/api/v1/admin/users/{target_id}/status", json={"is_active": False}, headers=bad_headers).status_code == 403


def test_lecturer_only_manages_lecturer_created_class_quizzes_and_attempts(client, db_session):
    lec1_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu1_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    _, stu2_headers = _register_and_login(client, "iso_q_stu2@duytan.edu.vn", "Isolation Stu 2", "STUDENT")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-LEC-QUIZ", "title": "Lecturer Quiz Management Isolation"},
        headers=lec1_headers,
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
                headers=lec1_headers,
            )
        assert up_res.status_code == 201

        # 1. Lecturer creates Quiz A (class quiz for all students)
        quiz_a_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Bài kiểm tra Giảng viên A", "num_questions": 2},
            headers=lec1_headers,
        )
        assert quiz_a_res.status_code == 201
        quiz_a_id = quiz_a_res.json()["id"]
        assert quiz_a_res.json()["is_assigned"] is True

        # 2. Student 1 & Student 2 create private self-practice Quizzes B & C
        quiz_b_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Tự luyện SV1 B", "num_questions": 2},
            headers=stu1_headers,
        )
        assert quiz_b_res.status_code == 201
        quiz_b_id = quiz_b_res.json()["id"]
        assert quiz_b_res.json()["is_assigned"] is False

        quiz_c_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes/generate",
            json={"title": "Tự luyện SV2 C", "num_questions": 2},
            headers=stu2_headers,
        )
        assert quiz_c_res.status_code == 201
        quiz_c_id = quiz_c_res.json()["id"]

        # 3. Verify GET /courses/{id}/quizzes visibility split
        lec_quizzes = client.get(f"/api/v1/courses/{course_id}/quizzes", headers=lec1_headers).json()
        assert [q["id"] for q in lec_quizzes] == [quiz_a_id]
        assert lec_quizzes[0]["is_assigned"] is True

        stu1_quizzes = client.get(f"/api/v1/courses/{course_id}/quizzes", headers=stu1_headers).json()
        assert {q["id"] for q in stu1_quizzes} == {quiz_a_id, quiz_b_id}
        assert quiz_c_id not in {q["id"] for q in stu1_quizzes}

        stu2_quizzes = client.get(f"/api/v1/courses/{course_id}/quizzes", headers=stu2_headers).json()
        assert {q["id"] for q in stu2_quizzes} == {quiz_a_id, quiz_c_id}
        assert quiz_b_id not in {q["id"] for q in stu2_quizzes}

        # 4. Both students take Quiz A; Student 1 also takes their private Quiz B
        qa_questions = db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_a_id).all()
        qb_questions = db_session.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_b_id).all()

        sub_a_s1 = client.post(
            f"/api/v1/quizzes/{quiz_a_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": q.correct_option} for q in qa_questions]},
            headers=stu1_headers,
        )
        sub_a_s2 = client.post(
            f"/api/v1/quizzes/{quiz_a_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": None} for q in qa_questions]},
            headers=stu2_headers,
        )
        sub_b_s1 = client.post(
            f"/api/v1/quizzes/{quiz_b_id}/submit",
            json={"answers": [{"question_id": q.id, "selected_option": q.correct_option} for q in qb_questions]},
            headers=stu1_headers,
        )
        assert sub_a_s1.status_code == 200 and sub_a_s2.status_code == 200 and sub_b_s1.status_code == 200
        att_b_id = sub_b_s1.json()["attempt_id"]

        # 5. Lecturer attempts feed ONLY contains attempts on Quiz A (with student metadata)
        lec_atts = client.get(f"/api/v1/courses/{course_id}/quiz-attempts", headers=lec1_headers).json()
        assert len(lec_atts) == 2
        assert all(att["quiz_id"] == quiz_a_id for att in lec_atts)
        assert {att["student_email"] for att in lec_atts} == {"student1@duytan.edu.vn", "iso_q_stu2@duytan.edu.vn"}
        assert all(att["student_name"] for att in lec_atts)

        # 6. Lecturer is blocked from viewing/deleting Student 1's private Quiz B or its attempts
        assert client.get(f"/api/v1/quizzes/{quiz_b_id}", headers=lec1_headers).status_code == 403
        assert client.delete(f"/api/v1/quizzes/{quiz_b_id}", headers=lec1_headers).status_code == 403
        assert client.get(f"/api/v1/quizzes/{quiz_b_id}/attempts", headers=lec1_headers).status_code == 403
        assert client.get(f"/api/v1/quiz-attempts/{att_b_id}", headers=lec1_headers).status_code == 403

        # Student 2 cannot open Student 1's private Quiz B, but CAN open Lecturer Quiz A
        assert client.get(f"/api/v1/quizzes/{quiz_b_id}", headers=stu2_headers).status_code == 403
        assert client.get(f"/api/v1/quizzes/{quiz_a_id}", headers=stu2_headers).status_code == 200
    finally:
        get_vector_store().delete_by_course(course_id=course_id)
