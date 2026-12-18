import io
import os
import pymupdf
import pytest

from app.models.document import Document, DocumentChunk
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt, QuizAttemptAnswer
from app.rag.vector_store import get_vector_store


def _make_blank_or_scanned_pdf_bytes() -> bytes:
    """Creates a valid %PDF- binary with 2 pages containing zero text (simulates scanned/empty PDF)."""
    doc = pymupdf.open()
    doc.new_page()
    doc.new_page()
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_part1_and_part2_upload_validation_reindex_and_cascading_delete(client, db_session):
    """
    Covers Part 1 RBAC + Part 2 & Part 4.1 PDF Upload Acceptance Criteria:
    1. Reject fake .txt/.exe renamed to .pdf (magic bytes %PDF- & MIME check).
    2. Reject empty/scanned PDF (< 50 chars) with clear Vietnamese message, no crash, 0 chunks.
    3. Upload real lecture PDF -> INDEXED, page_count > 0, chunk_count > 0, queryable via RAG immediately.
    4. Duplicate SHA-256 upload detection within same course (409 Conflict).
    5. Re-index / Retry endpoint works cleanly.
    6. Cascading Delete removes physical file on disk, DB rows, ChromaDB vectors, and RAG no longer returns data.
    7. Strict RBAC: unenrolled student blocked (403) on documents, download, chat, quiz; student blocked on upload/delete.
    """
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")

    # Register an unenrolled outsider student
    client.post("/api/v1/auth/register", json={
        "email": "outsider_student@duytan.edu.vn",
        "full_name": "Outsider Student",
        "password": "Password@123",
        "role_name": "STUDENT",
    })
    outsider_headers = _auth_headers(client, "outsider_student@duytan.edu.vn", "Password@123")

    # Block self-registration as ADMIN
    admin_self_reg = client.post("/api/v1/auth/register", json={
        "email": "fake_admin@duytan.edu.vn",
        "full_name": "Fake Admin",
        "password": "Password@123",
        "role_name": "ADMIN",
    })
    assert admin_self_reg.status_code == 403

    # Create a fresh course
    c_res = client.post("/api/v1/courses/", json={
        "course_code": "CMU-AUDIT-P2",
        "title": "Kiểm toán Upload & RAG Isolation",
        "description": "Course for Part 2 & Part 4 E2E verification",
    }, headers=lec_headers)
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    # Enroll student1, leave outsider_student unenrolled
    enr = client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)
    assert enr.status_code == 200

    # 1. Both outsider AND enrolled student are strictly forbidden (403) from uploading PDFs!
    fake_pdf = io.BytesIO(b"%PDF-1.4 dummy")
    outsider_up = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("lecture.pdf", fake_pdf, "application/pdf")},
        headers=outsider_headers,
    )
    assert outsider_up.status_code == 403

    stu_doc_pdf = pymupdf.open()
    stu_page = stu_doc_pdf.new_page()
    stu_page.insert_text(
        (50, 72),
        "Tai lieu on tap: Kien truc phan mem gom 3 tang Presentation, Business Logic va Data Access Layer.",
    )
    stu_pdf_bytes = stu_doc_pdf.tobytes()
    stu_doc_pdf.close()

    stu_up = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Student_Attempt.pdf", io.BytesIO(stu_pdf_bytes), "application/pdf")},
        headers=stu_headers,
    )
    assert stu_up.status_code == 403

    # 2. Fake .exe / .txt renamed to .pdf -> rejected (400) by %PDF- magic bytes check
    exe_as_pdf = io.BytesIO(b"MZ\x90\x00\x03\x00\x00\x00This is a Windows executable disguised as PDF")
    bad_magic_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("malware_disguised.pdf", exe_as_pdf, "application/pdf")},
        headers=lec_headers,
    )
    assert bad_magic_res.status_code == 400
    assert "%PDF-" in bad_magic_res.json()["detail"]

    txt_wrong_mime = io.BytesIO(b"Just plain text notes")
    bad_mime_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("notes.pdf", txt_wrong_mime, "text/plain")},
        headers=lec_headers,
    )
    assert bad_mime_res.status_code == 400

    # 3. Scanned / Blank PDF (< 50 chars) -> rejected with exact clear message & marked FAILED (0 chunks)
    blank_pdf_bytes = _make_blank_or_scanned_pdf_bytes()
    scan_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("scanned_slides.pdf", io.BytesIO(blank_pdf_bytes), "application/pdf")},
        headers=lec_headers,
    )
    assert scan_res.status_code == 400
    assert "không có lớp văn bản" in scan_res.json()["detail"]

    # 4. Upload real lecture PDF (with Path Traversal attempt in filename to test sanitization)
    sample_pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(sample_pdf_path, "rb") as f:
        real_bytes = f.read()

    up_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("../../Software_Engineering_Requirements_CMU.pdf", io.BytesIO(real_bytes), "application/pdf")},
        headers=lec_headers,
    )
    assert up_res.status_code == 201
    doc_json = up_res.json()
    doc_id = doc_json["id"]
    assert doc_json["status"] == "INDEXED"
    assert doc_json["lifecycle_status"] == "indexed"
    assert doc_json["page_count"] == 5
    assert doc_json["chunk_count"] > 0
    assert ".." not in doc_json["file_name"]

    # Verify physical file exists in uploads/course_{course_id}/
    db_doc = db_session.query(Document).filter(Document.id == doc_id).first()
    assert db_doc is not None
    physical_path = db_doc.file_path
    assert os.path.exists(physical_path)
    assert f"course_{course_id}" in physical_path

    # 5. Duplicate SHA-256 upload in same course -> 409 Conflict
    dup_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Copy_SE_CMU.pdf", io.BytesIO(real_bytes), "application/pdf")},
        headers=lec_headers,
    )
    assert dup_res.status_code == 409

    # 6. Outsider (unenrolled) student blocked (403) on list docs, download doc, create chat session
    assert client.get(f"/api/v1/courses/{course_id}/documents", headers=outsider_headers).status_code == 403
    assert client.get(f"/api/v1/documents/{doc_id}/download", headers=outsider_headers).status_code == 403
    assert client.post(f"/api/v1/courses/{course_id}/chat-sessions", json={"title": "Hack"}, headers=outsider_headers).status_code == 403

    # 7. Enrolled student immediately queries RAG on the newly uploaded PDF
    sess_res = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Kiểm tra tài liệu mới"},
        headers=stu_headers,
    )
    assert sess_res.status_code == 201
    session_id = sess_res.json()["id"]

    rag_res = client.post(
        f"/api/v1/chat-sessions/{session_id}/query",
        json={
            "query": "Vai trò của Product Owner và Scrum Master trong Scrum là gì?",
            "selected_document_ids": [doc_id],
        },
        headers=stu_headers,
    )
    assert rag_res.status_code == 200
    rag_data = rag_res.json()
    assert rag_data["has_insufficient_info"] is False
    assert len(rag_data["citations"]) >= 1
    assert rag_data["citations"][0]["document_id"] == doc_id

    # 8. Re-index endpoint works cleanly for Lecturer, forbidden (403) for Student
    assert client.post(f"/api/v1/documents/{doc_id}/reindex", headers=stu_headers).status_code == 403
    reindex_res = client.post(f"/api/v1/documents/{doc_id}/reindex", headers=lec_headers)
    assert reindex_res.status_code == 200
    assert reindex_res.json()["status"] == "INDEXED"
    assert reindex_res.json()["lifecycle_status"] == "indexed"

    # 9. Cascading Delete: Student forbidden (403), Lecturer deletes (204)
    assert client.delete(f"/api/v1/documents/{doc_id}", headers=stu_headers).status_code == 403
    del_res = client.delete(f"/api/v1/documents/{doc_id}", headers=lec_headers)
    assert del_res.status_code == 204

    # Verify: (a) file gone on disk, (b) Document & DocumentChunk gone in DB, (c) ChromaDB vectors gone, (d) RAG returns insufficient info
    assert not os.path.exists(physical_path)
    db_session.expire_all()
    assert db_session.query(Document).filter(Document.id == doc_id).first() is None
    assert db_session.query(DocumentChunk).filter(DocumentChunk.document_id == doc_id).count() == 0
    assert get_vector_store().count_course_chunks(course_id=course_id) == 0

    rag_after_del = client.post(
        f"/api/v1/chat-sessions/{session_id}/query",
        json={"query": "Vai trò của Product Owner và Scrum Master trong Scrum là gì?"},
        headers=stu_headers,
    )
    assert rag_after_del.status_code == 200
    assert rag_after_del.json()["has_insufficient_info"] is True
    assert len(rag_after_del.json()["citations"]) == 0


def test_part3_and_part4_quiz_20_and_30_grading_and_study_advisor(client, db_session):
    """
    Covers Part 3 & Part 4.2 Practice Quiz Acceptance Criteria:
    1. Strictly validate 20 <= num_questions <= 30 on POST /api/v1/quizzes/generate.
    2. Generate 20-question quiz AND 30-question quiz from selected indexed PDF without JSON errors;
       every question has 4 distinct options A/B/C/D, topic, source_doc_name, source_document_id, source_page_number.
    3. Submit attempt with intentional wrong & unanswered questions -> accurate grading (score, score_scale_10, grade_label),
       persists QuizAttempt & QuizAttemptAnswer rows in DB, and returns `study_advice.weak_topics` pinpointing exact
       document name and page numbers of the missed questions!
    4. Submit 100% correct attempt -> `is_perfect_score=True` with congratulatory summary and 0 weak_topics.
    """
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")

    # Setup course + enroll student + upload PDF
    c_res = client.post("/api/v1/courses/", json={
        "course_code": "CMU-QUIZ-30",
        "title": "Kiểm thử Trắc nghiệm 20-30 Câu & Lời khuyên Ôn tập",
    }, headers=lec_headers)
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]
    client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)

    sample_pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(sample_pdf_path, "rb") as f:
        up_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
            headers=lec_headers,
        )
    assert up_res.status_code == 201
    doc_id = up_res.json()["id"]

    # 1. Validate bounds (< 20 or > 30 or empty selected_document_ids rejected with 422)
    too_few = client.post("/api/v1/quizzes/generate", json={
        "course_id": course_id,
        "selected_document_ids": [doc_id],
        "num_questions": 10,
        "difficulty": "mixed",
    }, headers=stu_headers)
    assert too_few.status_code == 422

    too_many = client.post("/api/v1/quizzes/generate", json={
        "course_id": course_id,
        "selected_document_ids": [doc_id],
        "num_questions": 35,
        "difficulty": "mixed",
    }, headers=stu_headers)
    assert too_many.status_code == 422

    # 2. Generate 20-question Quiz
    q20_res = client.post("/api/v1/quizzes/generate", json={
        "course_id": course_id,
        "selected_document_ids": [doc_id],
        "num_questions": 20,
        "difficulty": "mixed",
    }, headers=stu_headers)
    assert q20_res.status_code == 201
    q20_data = q20_res.json()
    quiz20_id = q20_data["id"]
    assert q20_data["total_questions"] == 20
    assert len(q20_data["questions"]) == 20

    # Verify every question has 4 distinct options, topic, source_doc_name, source_page_number, and hides answer key
    seen_q20_texts = set()
    for idx, q in enumerate(q20_data["questions"], 1):
        assert q["question_index"] == idx
        assert len(q["options"]) == 4
        assert len({opt.strip().lower() for opt in q["options"]}) == 4
        assert len(q["topic"]) >= 3
        assert q["source_doc_name"] == "Software_Engineering_Requirements_CMU.pdf"
        assert q["source_document_id"] == doc_id
        assert 1 <= q["source_page_number"] <= 5
        assert "correct_option" not in q
        seen_q20_texts.add(q["question_text"])
    assert len(seen_q20_texts) == 20

    # 3. Generate 30-question Quiz (3 batches of 10)
    q30_res = client.post("/api/v1/quizzes/generate", json={
        "course_id": course_id,
        "selected_document_ids": [doc_id],
        "num_questions": 30,
        "difficulty": "hard",
    }, headers=stu_headers)
    assert q30_res.status_code == 201
    q30_data = q30_res.json()
    assert q30_data["total_questions"] == 30
    assert len(q30_data["questions"]) == 30
    assert len({q["question_text"] for q in q30_data["questions"]}) == 30

    # 4. Intentional partial wrong + unanswered submission on the 20-question Quiz
    db_questions = (
        db_session.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == quiz20_id)
        .order_by(QuizQuestion.question_index.asc())
        .all()
    )
    assert len(db_questions) == 20

    # Answer first 14 right, next 4 intentionally wrong, last 2 unanswered -> 14/20 = 70% = 7.0/10 ("Khá")
    letters = ["A", "B", "C", "D"]
    submission_answers = []
    expected_missed_pages = set()
    expected_missed_topics = set()

    for i, db_q in enumerate(db_questions):
        if i < 14:
            chosen = db_q.correct_option
        elif i < 18:
            wrong_choices = [lt for lt in letters if lt != db_q.correct_option]
            chosen = wrong_choices[0]
            expected_missed_pages.add(db_q.source_page)
            expected_missed_topics.add(db_q.topic)
        else:
            chosen = None
            expected_missed_pages.add(db_q.source_page)
            expected_missed_topics.add(db_q.topic)

        submission_answers.append({
            "question_id": db_q.id,
            "selected_option": chosen,
        })

    submit_res = client.post(
        f"/api/v1/quizzes/{quiz20_id}/submit",
        json={"answers": submission_answers, "duration_seconds": 320},
        headers=stu_headers,
    )
    assert submit_res.status_code == 200
    graded = submit_res.json()
    assert graded["score"] == 14
    assert graded["correct_count"] == 14
    assert graded["wrong_count"] == 4
    assert graded["unanswered_count"] == 2
    assert graded["total_questions"] == 20
    assert graded["percentage"] == 70.0
    assert graded["score_scale_10"] == 7.0
    assert graded["grade_label"] == "Khá"
    assert graded["duration_seconds"] == 320

    # Verify DB persistence in BOTH quiz_attempts AND quiz_attempt_answers
    attempt_id = graded["attempt_id"]
    att_row = db_session.query(QuizAttempt).filter(QuizAttempt.id == attempt_id).first()
    assert att_row is not None
    assert att_row.score_scale_10 == 7.0
    ans_rows = db_session.query(QuizAttemptAnswer).filter(QuizAttemptAnswer.attempt_id == attempt_id).all()
    assert len(ans_rows) == 20

    # Verify StudyAdvice pinpoints exact topics, exact document name, and exact page numbers of missed questions
    advice = graded["study_advice"]
    assert advice["is_perfect_score"] is False
    assert len(advice["weak_topics"]) >= 1
    weak_topic_names = {wt["topic"] for wt in advice["weak_topics"]}
    assert weak_topic_names == expected_missed_topics

    all_ref_text = " | ".join(
        ref for wt in advice["weak_topics"] for ref in wt["documents_and_pages"]
    )
    assert "Software_Engineering_Requirements_CMU.pdf" in all_ref_text
    for p in expected_missed_pages:
        assert f"Trang {p}" in all_ref_text

    # Verify historical attempt detail endpoint
    detail_res = client.get(f"/api/v1/quiz-attempts/{attempt_id}", headers=stu_headers)
    assert detail_res.status_code == 200
    assert detail_res.json()["score_scale_10"] == 7.0
    assert len(detail_res.json()["study_advice"]["weak_topics"]) >= 1

    # 5. Perfect 100% Score Scenario -> praise & 0 weak_topics
    perfect_answers = [
        {"question_id": db_q.id, "selected_option": db_q.correct_option}
        for db_q in db_questions
    ]
    perf_res = client.post(
        f"/api/v1/quizzes/{quiz20_id}/submit",
        json={"answers": perfect_answers, "duration_seconds": 210},
        headers=stu_headers,
    )
    assert perf_res.status_code == 200
    perf_data = perf_res.json()
    assert perf_data["score"] == 20
    assert perf_data["score_scale_10"] == 10.0
    assert perf_data["grade_label"] == "Xuất sắc"
    assert perf_data["study_advice"]["is_perfect_score"] is True
    assert perf_data["study_advice"]["weak_topics"] == []

    # 6. Verify Course Analytics Dashboard API (Personal scope sees self-practice; Class scope excludes self-practice)
    stu_analytics = client.get(f"/api/v1/courses/{course_id}/analytics", headers=stu_headers)
    assert stu_analytics.status_code == 200
    assert stu_analytics.json()["scope"] == "personal"
    assert stu_analytics.json()["overview"]["total_attempts"] >= 2

    lec_analytics_before = client.get(f"/api/v1/courses/{course_id}/analytics", headers=lec_headers)
    assert lec_analytics_before.status_code == 200
    assert lec_analytics_before.json()["scope"] == "class"
    assert lec_analytics_before.json()["overview"]["total_attempts"] == 0

    lec_q20_res = client.post(
        "/api/v1/quizzes/generate",
        json={
            "course_id": course_id,
            "selected_document_ids": [doc_id],
            "num_questions": 20,
            "difficulty": "mixed",
        },
        headers=lec_headers,
    )
    assert lec_q20_res.status_code == 201
    lec_quiz_id = lec_q20_res.json()["id"]
    lec_questions = (
        db_session.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == lec_quiz_id)
        .order_by(QuizQuestion.question_index.asc())
        .all()
    )
    assert len(lec_questions) == 20

    lec_wrong_answers = [
        {
            "question_id": q.id,
            "selected_option": [lt for lt in letters if lt != q.correct_option][0],
        }
        for q in lec_questions
    ]
    assert (
        client.post(
            f"/api/v1/quizzes/{lec_quiz_id}/submit",
            json={"answers": lec_wrong_answers, "duration_seconds": 180},
            headers=stu_headers,
        ).status_code
        == 200
    )

    lec_right_answers = [
        {"question_id": q.id, "selected_option": q.correct_option}
        for q in lec_questions
    ]
    assert (
        client.post(
            f"/api/v1/quizzes/{lec_quiz_id}/submit",
            json={"answers": lec_right_answers, "duration_seconds": 150},
            headers=stu_headers,
        ).status_code
        == 200
    )

    lec_analytics = client.get(f"/api/v1/courses/{course_id}/analytics", headers=lec_headers)
    assert lec_analytics.status_code == 200
    a_data = lec_analytics.json()
    assert a_data["scope"] == "class"
    assert a_data["overview"]["total_attempts"] >= 2
    assert a_data["overview"]["indexed_documents"] >= 1
    assert len(a_data["grade_distribution"]) == 4
    assert len(a_data["top_weak_topics"]) >= 1
    assert len(a_data["student_progress"]) >= 1

    # 7. Verify Security Headers, Inline PDF Viewer header & Unaccented Vietnamese Hybrid RAG Search
    inline_dl = client.get(f"/api/v1/documents/{doc_id}/download?inline=true", headers=stu_headers)
    assert inline_dl.status_code == 200
    assert "inline" in inline_dl.headers.get("content-disposition", "").lower()
    assert inline_dl.headers.get("x-content-type-options") == "nosniff"
    assert "x-process-time-ms" in inline_dl.headers

    sess = client.post(
        f"/api/v1/courses/{course_id}/chat-sessions",
        json={"title": "Test tieng Viet khong dau"},
        headers=stu_headers,
    ).json()
    unaccented_q = client.post(
        f"/api/v1/chat-sessions/{sess['id']}/query",
        json={"query": "yeu cau chuc nang va phi chuc nang la gi", "selected_document_ids": [doc_id]},
        headers=stu_headers,
    )
    assert unaccented_q.status_code == 200
    assert unaccented_q.json()["has_insufficient_info"] is False
    assert len(unaccented_q.json()["citations"]) >= 1
