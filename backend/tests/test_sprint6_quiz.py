import os
import pytest
from app.models.document import DocumentChunk
from app.rag.quiz_generator import QuizGenerator


def test_quiz_generator_prompt_and_parsing():
    """
    SS-602, SS-609: Test Prompt Builder & JSON Parser for Quiz Generation.
    """
    # 1. Test Prompt Builder
    mock_chunk = DocumentChunk(
        id="chunk_test_1",
        document_id=1,
        page_number=3,
        chunk_index=0,
        content="Scrum là một khung làm việc (framework) lặp và tăng trưởng cho việc phát triển sản phẩm phức tạp.",
        token_count=25
    )
    prompt = QuizGenerator.build_quiz_prompt([mock_chunk], num_questions=1)
    assert "CMU-SE" in prompt
    assert "Trang: 3" in prompt
    assert "correct_option_index" in prompt

    # 2. Test Safe JSON Parsing with Markdown code fences
    llm_output_markdown = """```json
[
  {
    "question_text": "Theo bài giảng trang 3, Scrum được định nghĩa là gì?",
    "options": [
      "Một quy trình lập trình tuyến tính thác nước",
      "Một khung làm việc lặp và tăng trưởng cho việc phát triển sản phẩm phức tạp",
      "Một ngôn ngữ lập trình hướng đối tượng",
      "Một hệ quản trị cơ sở dữ liệu phân tán"
    ],
    "correct_option_index": 1,
    "explanation": "Tài liệu trang 3 định nghĩa rõ ràng Scrum là một framework lặp và tăng trưởng.",
    "source_document": "CMU_SE450_Lecture.pdf",
    "source_page": 3
  }
]
```"""
    parsed = QuizGenerator.parse_llm_quiz_response(llm_output_markdown)
    assert len(parsed) == 1
    assert parsed[0]["correct_option_index"] == 1
    assert len(parsed[0]["options"]) == 4
    assert parsed[0]["source_page"] == 3

    # 3. Test Fallback when response is invalid
    invalid_output = "I cannot generate a quiz right now."
    fallback = QuizGenerator.parse_llm_quiz_response(invalid_output, fallback_chunks=[mock_chunk])
    assert len(fallback) == 1
    assert len(fallback[0]["options"]) == 4
    assert fallback[0]["correct_option_index"] in [0, 1, 2, 3]


def test_quiz_full_lifecycle_and_grading(client):
    """
    SS-601, SS-603, SS-604, SS-610:
    Test Quiz creation, update, submission, grading with duration, attempts history, and deletion.
    """
    # 1. Login as Lecturer
    lec_login = client.post("/api/v1/auth/login", json={
        "email": "lecturer1@duytan.edu.vn",
        "password": "Password@123"
    })
    assert lec_login.status_code == 200
    lec_token = lec_login.json()["access_token"]
    lec_headers = {"Authorization": f"Bearer {lec_token}"}

    # 2. Login as Student
    stu_login = client.post("/api/v1/auth/login", json={
        "email": "student1@duytan.edu.vn",
        "password": "Password@123"
    })
    assert stu_login.status_code == 200
    stu_token = stu_login.json()["access_token"]
    stu_headers = {"Authorization": f"Bearer {stu_token}"}

    # 3. Create Course
    create_course = client.post("/api/v1/courses/", json={
        "course_code": "CMU-SPRINT6-QUIZ",
        "title": "Kiểm thử Sprint 6 Quiz & Practice",
        "description": "Khoá học kiểm thử đề thi trắc nghiệm AI",
    }, headers=lec_headers)
    assert create_course.status_code == 201
    course_id = create_course.json()["id"]
    enroll_code = create_course.json()["enrollment_code"]

    # Student enrolls
    client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers)

    # 4. Upload sample PDF
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(pdf_path, "rb") as f:
        upload_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
            data={"title": "Bài giảng yêu cầu phần mềm Sprint 6"},
            headers=lec_headers,
        )
    assert upload_res.status_code == 201

    # 2. Lecturer generates Quiz (SS-603)
    gen_res = client.post(
        f"/api/v1/courses/{course_id}/quizzes/generate",
        json={"title": "Đề thi kiểm tra Sprint 6", "description": "Bài ôn tập CMU-SE 450", "num_questions": 3},
        headers=lec_headers,
    )
    assert gen_res.status_code == 201
    quiz_data = gen_res.json()
    quiz_id = quiz_data["id"]
    assert quiz_data["total_questions"] == 3
    assert len(quiz_data["questions"]) == 3

    # 3. Student views Quiz (SS-605)
    get_res = client.get(f"/api/v1/quizzes/{quiz_id}", headers=stu_headers)
    assert get_res.status_code == 200
    questions = get_res.json()["questions"]
    assert len(questions) == 3

    # 4. Student submits Quiz Attempt with duration (SS-604, SS-606)
    # Answers 1st correct, 2nd wrong, 3rd unanswered (-1)
    ans1 = questions[0]["id"]
    submit_res = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={
            "answers": [0, 99, -1],
            "duration_seconds": 145  # 2m 25s
        },
        headers=stu_headers,
    )
    assert submit_res.status_code == 200
    result_data = submit_res.json()
    assert result_data["quiz_id"] == quiz_id
    assert result_data["total_questions"] == 3
    assert result_data["duration_seconds"] == 145
    assert len(result_data["results"]) == 3
    assert "explanation" in result_data["results"][0]

    duplicate_answers = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={"answers": [
            {"question_id": ans1, "selected_option": "A"},
            {"question_id": ans1, "selected_option": "B"},
        ]},
        headers=stu_headers,
    )
    assert duplicate_answers.status_code == 422

    foreign_question = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={"answers": [{"question_id": 999999, "selected_option": "A"}]},
        headers=stu_headers,
    )
    assert foreign_question.status_code == 422

    invalid_option = client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        json={"answers": [{"question_id": ans1, "selected_option": "Z"}]},
        headers=stu_headers,
    )
    assert invalid_option.status_code == 422

    # 5. Check Quiz Attempts History (SS-608)
    att_res = client.get(f"/api/v1/quizzes/{quiz_id}/attempts", headers=stu_headers)
    assert att_res.status_code == 200
    attempts = att_res.json()
    assert len(attempts) >= 1
    assert attempts[0]["duration_seconds"] == 145

    # Course-wide attempts for student progress chart
    course_att_res = client.get(f"/api/v1/courses/{course_id}/quiz-attempts", headers=stu_headers)
    assert course_att_res.status_code == 200
    assert len(course_att_res.json()) >= 1

    # 6. Lecturer Updates Quiz Details (SS-603)
    put_res = client.put(
        f"/api/v1/quizzes/{quiz_id}",
        json={"title": "Đề thi kiểm tra Sprint 6 (Đã cập nhật)", "description": "Mô tả mới"},
        headers=lec_headers,
    )
    assert put_res.status_code == 200
    assert put_res.json()["title"] == "Đề thi kiểm tra Sprint 6 (Đã cập nhật)"

    # Student cannot update quiz
    stu_put = client.put(f"/api/v1/quizzes/{quiz_id}", json={"title": "Hack"}, headers=stu_headers)
    assert stu_put.status_code == 403

    # 7. Lecturer Deletes Quiz
    del_res = client.delete(f"/api/v1/quizzes/{quiz_id}", headers=lec_headers)
    assert del_res.status_code == 200

    # Verify quiz deleted
    get_deleted = client.get(f"/api/v1/quizzes/{quiz_id}", headers=stu_headers)
    assert get_deleted.status_code == 404
