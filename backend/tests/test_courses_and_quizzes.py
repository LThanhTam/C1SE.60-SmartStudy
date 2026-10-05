import os
import pytest


def test_course_crud_and_enrollment(client):
    # 1. Login as Lecturer
    lecturer_login = client.post("/api/v1/auth/login", json={
        "email": "lecturer1@duytan.edu.vn",
        "password": "Password@123"
    })
    assert lecturer_login.status_code == 200
    lecturer_token = lecturer_login.json()["access_token"]
    lec_headers = {"Authorization": f"Bearer {lecturer_token}"}

    # 2. Lecturer creates course
    course_payload = {
        "course_code": "CMU-SE-TEST",
        "title": "Kỹ thuật phần mềm nâng cao",
        "description": "Môn học kiểm thử Capstone",
        "semester": "Học kỳ 1 - 2026"
    }
    create_res = client.post("/api/v1/courses/", json=course_payload, headers=lec_headers)
    assert create_res.status_code == 201
    course_data = create_res.json()
    course_id = course_data["id"]
    enroll_code = course_data["enrollment_code"]
    assert len(enroll_code) == 6

    # 3. Login as Student
    student_login = client.post("/api/v1/auth/login", json={
        "email": "student1@duytan.edu.vn",
        "password": "Password@123"
    })
    stu_token = student_login.json()["access_token"]
    stu_headers = {"Authorization": f"Bearer {stu_token}"}

    # 4. Student enrolls via code
    enroll_res = client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)
    assert enroll_res.status_code == 200
    assert enroll_res.json()["id"] == course_id

    # 5. Student views course list -> course must be listed
    stu_courses = client.get("/api/v1/courses/", headers=stu_headers)
    assert stu_courses.status_code == 200
    course_ids = [c["id"] for c in stu_courses.json()]
    assert course_id in course_ids


def test_document_upload_and_chat_rag(client):
    # 1. Login as Lecturer
    lecturer_login = client.post("/api/v1/auth/login", json={
        "email": "lecturer1@duytan.edu.vn",
        "password": "Password@123"
    })
    lec_token = lecturer_login.json()["access_token"]
    lec_headers = {"Authorization": f"Bearer {lec_token}"}

    # 2. Create course
    course_res = client.post("/api/v1/courses/", json={
        "course_code": "CMU-RAG-CHAT",
        "title": "RAG Chat Testing Course",
        "description": "Khóa học test RAG Chat",
    }, headers=lec_headers)
    course_id = course_res.json()["id"]
    enroll_code = course_res.json()["enrollment_code"]

    # 3. Upload sample PDF
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(pdf_path, "rb") as f:
        upload_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
            data={"title": "Bài giảng yêu cầu phần mềm"},
            headers=lec_headers
        )
    assert upload_res.status_code == 201
    doc_data = upload_res.json()
    assert doc_data["status"] == "INDEXED"
    assert doc_data["total_pages"] == 5
    assert doc_data["total_chunks"] >= 5

    # 4. Student enrolls
    stu_login = client.post("/api/v1/auth/login", json={
        "email": "student1@duytan.edu.vn",
        "password": "Password@123"
    })
    stu_token = stu_login.json()["access_token"]
    stu_headers = {"Authorization": f"Bearer {stu_token}"}
    client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)

    # 5. Student creates Chat Session
    session_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Hỏi bài tập Sprint 1"},
        headers=stu_headers
    )
    assert session_res.status_code == 201
    session_id = session_res.json()["id"]

    # 6. Student asks Question to RAG
    query_res = client.post(
        f"/api/v1/chat-sessions/{session_id}/query",
        json={"query": "Yêu cầu chức năng là gì?"},
        headers=stu_headers
    )
    assert query_res.status_code == 200
    answer_data = query_res.json()
    assert answer_data["role"] == "assistant"
    assert len(answer_data["content"]) > 20
    assert len(answer_data["citations"]) > 0
    assert answer_data["has_insufficient_info"] is False

    # 7. Generate Practice Quiz
    quiz_res = client.post(
        f"/api/v1/courses/{course_id}/quizzes/generate",
        json={"title": "Quiz 1: Kỹ thuật yêu cầu", "num_questions": 3},
        headers=lec_headers
    )
    assert quiz_res.status_code == 201
    quiz_data = quiz_res.json()
    quiz_id = quiz_data["id"]
    assert quiz_data["total_questions"] >= 1

    # 8. Student submits Quiz attempt
    submit_res = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={"answers": [0, 1, 2]},
        headers=stu_headers
    )
    assert submit_res.status_code == 200
    res_data = submit_res.json()
    assert "score" in res_data
    assert "percentage" in res_data
    assert len(res_data["results"]) >= 1
    assert "explanation" in res_data["results"][0]
