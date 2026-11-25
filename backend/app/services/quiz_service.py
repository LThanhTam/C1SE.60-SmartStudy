from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.course import Course, CourseEnrollment
from app.models.document import Document, DocumentChunk
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt
from app.models.user import User
from app.schemas.quiz import (
    QuizGenerateRequest,
    QuizResponse,
    QuizSubmitRequest,
    QuizUpdate,
    QuestionResultItem,
    QuizResultResponse,
    QuizAttemptResponse,
)
from app.rag.quiz_generator import QuizGenerator


class QuizService:
    @staticmethod
    def generate_quiz(
        db: Session,
        course_id: int,
        req: QuizGenerateRequest,
        user: User,
    ) -> QuizResponse:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        # Check permissions: Lecturer or Admin, or enrolled Student for practice
        role_name = user.role.name if user.role else "STUDENT"
        if role_name == "STUDENT":
            is_enrolled = db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.user_id == user.id,
            ).first()
            if not is_enrolled:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Bạn cần tham gia môn học này để tạo câu hỏi ôn tập."
                )
        elif role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên môn học hoặc Admin mới có quyền tạo bộ câu hỏi Quiz."
            )

        # Query chunks
        query = db.query(DocumentChunk).filter(DocumentChunk.course_id == course_id)
        if req.document_ids:
            query = query.filter(DocumentChunk.document_id.in_(req.document_ids))
        chunks = query.all()

        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Môn học chưa có tài liệu nào được xử lý để sinh câu hỏi trắc nghiệm."
            )

        # Generate questions
        raw_questions = QuizGenerator.generate_questions_from_chunks(
            chunks=chunks,
            num_questions=req.num_questions,
        )

        quiz = Quiz(
            course_id=course_id,
            creator_id=user.id,
            title=req.title,
            description=req.description,
            total_questions=len(raw_questions),
        )
        db.add(quiz)
        db.commit()
        db.refresh(quiz)

        for q_data in raw_questions:
            q_row = QuizQuestion(
                quiz_id=quiz.id,
                question_text=q_data["question_text"],
                options=q_data["options"],
                correct_option_index=q_data["correct_option_index"],
                explanation=q_data["explanation"],
                source_document=q_data["source_document"],
                source_page=q_data["source_page"],
            )
            db.add(q_row)

        db.commit()
        db.refresh(quiz)
        return QuizResponse.model_validate(quiz)

    @staticmethod
    def get_course_quizzes(db: Session, course_id: int, user: User) -> List[QuizResponse]:
        quizzes = db.query(Quiz).filter(Quiz.course_id == course_id).all()
        return [QuizResponse.model_validate(q) for q in quizzes]

    @staticmethod
    def get_quiz_by_id(db: Session, quiz_id: int, user: User) -> QuizResponse:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")
        return QuizResponse.model_validate(quiz)

    @staticmethod
    def submit_attempt(
        db: Session,
        quiz_id: int,
        submit_req: QuizSubmitRequest,
        user: User,
    ) -> QuizResultResponse:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")

        questions = db.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz_id).order_by(QuizQuestion.id.asc()).all()
        if not questions:
            raise HTTPException(status_code=400, detail="Bài Quiz không có câu hỏi.")

        results: List[QuestionResultItem] = []
        score = 0

        for idx, q in enumerate(questions):
            user_choice = submit_req.answers[idx] if idx < len(submit_req.answers) else -1
            is_correct = (user_choice == q.correct_option_index)
            if is_correct:
                score += 1

            results.append(
                QuestionResultItem(
                    question_id=q.id,
                    question_text=q.question_text,
                    options=q.options,
                    user_answer=user_choice,
                    correct_answer=q.correct_option_index,
                    is_correct=is_correct,
                    explanation=q.explanation,
                    source_document=q.source_document,
                    source_page=q.source_page,
                )
            )

        total_q = len(questions)
        pct = round((score / total_q) * 100, 2)

        attempt = QuizAttempt(
            quiz_id=quiz_id,
            user_id=user.id,
            score=score,
            total_questions=total_q,
            duration_seconds=submit_req.duration_seconds or 0,
            user_answers=submit_req.answers,
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

        return QuizResultResponse(
            attempt_id=attempt.id,
            quiz_id=quiz.id,
            score=score,
            total_questions=total_q,
            percentage=pct,
            duration_seconds=attempt.duration_seconds,
            results=results,
        )

    @staticmethod
    def update_quiz(
        db: Session,
        quiz_id: int,
        req: QuizUpdate,
        user: User,
    ) -> QuizResponse:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and quiz.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên tạo đề hoặc Admin mới có quyền chỉnh sửa bài Quiz."
            )

        if req.title is not None:
            quiz.title = req.title
        if req.description is not None:
            quiz.description = req.description

        db.commit()
        db.refresh(quiz)
        return QuizResponse.model_validate(quiz)

    @staticmethod
    def delete_quiz(
        db: Session,
        quiz_id: int,
        user: User,
    ) -> dict:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and quiz.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên tạo đề hoặc Admin mới có quyền xóa bài Quiz."
            )

        db.delete(quiz)
        db.commit()
        return {"message": "Đã xóa bài Quiz thành công."}

    @staticmethod
    def get_quiz_attempts(
        db: Session,
        quiz_id: int,
        user: User,
    ) -> List[QuizAttemptResponse]:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")

        role_name = user.role.name if user.role else "STUDENT"
        query = db.query(QuizAttempt).filter(QuizAttempt.quiz_id == quiz_id)
        if role_name == "STUDENT":
            query = query.filter(QuizAttempt.user_id == user.id)
        attempts = query.order_by(QuizAttempt.completed_at.desc()).all()

        return [
            QuizAttemptResponse(
                id=att.id,
                quiz_id=att.quiz_id,
                quiz_title=quiz.title,
                score=att.score,
                total_questions=att.total_questions,
                percentage=round((att.score / max(1, att.total_questions)) * 100, 2),
                duration_seconds=att.duration_seconds or 0,
                completed_at=att.completed_at,
            )
            for att in attempts
        ]

    @staticmethod
    def get_course_attempts(
        db: Session,
        course_id: int,
        user: User,
    ) -> List[QuizAttemptResponse]:
        role_name = user.role.name if user.role else "STUDENT"
        query = db.query(QuizAttempt).join(Quiz, QuizAttempt.quiz_id == Quiz.id).filter(Quiz.course_id == course_id)
        if role_name == "STUDENT":
            query = query.filter(QuizAttempt.user_id == user.id)
        attempts = query.order_by(QuizAttempt.completed_at.asc()).all()

        return [
            QuizAttemptResponse(
                id=att.id,
                quiz_id=att.quiz_id,
                quiz_title=att.quiz.title if att.quiz else "Bài Quiz",
                score=att.score,
                total_questions=att.total_questions,
                percentage=round((att.score / max(1, att.total_questions)) * 100, 2),
                duration_seconds=att.duration_seconds or 0,
                completed_at=att.completed_at,
            )
            for att in attempts
        ]
