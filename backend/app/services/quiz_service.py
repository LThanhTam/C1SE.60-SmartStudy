from typing import List, Optional, Dict
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.course import Course
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.quiz import Quiz, QuizQuestion, QuizAttempt, QuizAttemptAnswer
from app.models.user import User
from app.schemas.quiz import (
    PracticeQuizGenerateRequest,
    QuizGenerateRequest,
    QuizResponse,
    QuizSubmitRequest,
    QuizAnswerSubmissionItem,
    QuizUpdate,
    QuestionResultItem,
    QuizResultResponse,
    QuizAttemptResponse,
    StudyAdviceResponse,
)
from app.services.course_service import CourseService
from app.services.study_advisor_service import StudyAdvisorService
from app.rag.quiz_generator import QuizGenerator, INDEX_TO_LETTER, LETTER_TO_INDEX


class QuizService:
    @staticmethod
    def _create_quiz_from_chunks(
        db: Session,
        course: Course,
        user: User,
        chunks: List[DocumentChunk],
        selected_doc_ids: List[int],
        num_questions: int,
        difficulty: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
    ) -> QuizResponse:
        raw_questions = QuizGenerator.generate_questions_from_chunks(
            chunks=chunks,
            num_questions=num_questions,
            difficulty=difficulty,
        )

        if not raw_questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không thể trích xuất câu hỏi từ các tài liệu đã chọn. Vui lòng kiểm tra nội dung PDF.",
            )

        diff_label = {
            "easy": "Dễ",
            "medium": "Trung bình",
            "hard": "Khó",
            "mixed": "Hỗn hợp",
        }.get(difficulty, "Hỗn hợp")

        final_title = (title or "").strip() or f"Đề kiểm tra {len(raw_questions)} câu ({diff_label}) - {course.course_code}"

        quiz = Quiz(
            course_id=course.id,
            creator_id=user.id,
            title=final_title,
            description=description or f"Bộ {len(raw_questions)} câu hỏi trắc nghiệm bám sát {len(selected_doc_ids)} tài liệu đã chọn.",
            difficulty=difficulty,
            selected_document_ids=selected_doc_ids,
            total_questions=len(raw_questions),
        )
        db.add(quiz)
        db.commit()
        db.refresh(quiz)

        for idx, q_data in enumerate(raw_questions, 1):
            corr_idx = int(q_data["correct_option_index"])
            corr_opt = q_data.get("correct_option") or INDEX_TO_LETTER.get(corr_idx, "A")
            q_row = QuizQuestion(
                quiz_id=quiz.id,
                question_index=int(q_data.get("question_index") or idx),
                question_text=q_data["question_text"],
                options=q_data["options"],
                correct_option_index=corr_idx,
                correct_option=corr_opt,
                explanation=q_data["explanation"],
                topic=q_data.get("topic") or "Kiến thức trọng tâm bài giảng",
                source_document=q_data.get("source_doc_name") or q_data.get("source_document"),
                source_document_id=q_data.get("source_document_id"),
                source_page=q_data.get("source_page_number") or q_data.get("source_page") or 1,
                source_snippet=q_data.get("source_snippet"),
            )
            db.add(q_row)

        db.commit()
        db.refresh(quiz)
        return QuizResponse.model_validate(quiz)

    @staticmethod
    def generate_practice_quiz_strict(
        db: Session,
        req: PracticeQuizGenerateRequest,
        user: User,
    ) -> QuizResponse:
        """
        Strict 20-30 question generator for POST /api/v1/quizzes/generate.
        Validates RBAC enrollment, >=1 INDEXED document in course_id, and 20 <= num_questions <= 30.
        """
        course = CourseService.get_course_by_id(db=db, course_id=req.course_id, user=user)

        if not req.selected_document_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vui lòng chọn ít nhất 1 tài liệu đã lập chỉ mục (indexed) để sinh đề kiểm tra.",
            )

        indexed_docs = db.query(Document).filter(
            Document.course_id == req.course_id,
            Document.id.in_(req.selected_document_ids),
            Document.status == DocumentStatus.INDEXED,
        ).all()

        if not indexed_docs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không có tài liệu nào ở trạng thái Đã lập chỉ mục (INDEXED) trong danh sách đã chọn.",
            )

        valid_doc_ids = [d.id for d in indexed_docs]
        chunks = (
            db.query(DocumentChunk)
            .options(joinedload(DocumentChunk.document))
            .filter(
                DocumentChunk.course_id == req.course_id,
                DocumentChunk.document_id.in_(valid_doc_ids),
            )
            .all()
        )

        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Các tài liệu đã chọn không có dữ liệu phân đoạn (chunks) để tạo câu hỏi.",
            )

        return QuizService._create_quiz_from_chunks(
            db=db,
            course=course,
            user=user,
            chunks=chunks,
            selected_doc_ids=valid_doc_ids,
            num_questions=req.num_questions,
            difficulty=req.difficulty,
            title=req.title,
            description=req.description,
        )

    @staticmethod
    def generate_quiz(
        db: Session,
        course_id: int,
        req: QuizGenerateRequest,
        user: User,
    ) -> QuizResponse:
        """
        Course-scoped endpoint POST /api/v1/courses/{course_id}/quizzes/generate.
        """
        course = CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

        requested_ids = req.selected_document_ids if req.selected_document_ids is not None else req.document_ids
        doc_query = db.query(Document).filter(
            Document.course_id == course_id,
            Document.status == DocumentStatus.INDEXED,
        )
        if requested_ids is not None:
            if len(requested_ids) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Vui lòng chọn ít nhất 1 tài liệu đã lập chỉ mục để sinh câu hỏi.",
                )
            doc_query = doc_query.filter(Document.id.in_(requested_ids))

        indexed_docs = doc_query.all()
        if not indexed_docs:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Môn học chưa có tài liệu nào ở trạng thái INDEXED phù hợp để sinh câu hỏi trắc nghiệm.",
            )

        valid_doc_ids = [d.id for d in indexed_docs]
        chunks = (
            db.query(DocumentChunk)
            .options(joinedload(DocumentChunk.document))
            .filter(
                DocumentChunk.course_id == course_id,
                DocumentChunk.document_id.in_(valid_doc_ids),
            )
            .all()
        )
        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Môn học chưa có tài liệu nào được xử lý để sinh câu hỏi trắc nghiệm.",
            )

        return QuizService._create_quiz_from_chunks(
            db=db,
            course=course,
            user=user,
            chunks=chunks,
            selected_doc_ids=valid_doc_ids,
            num_questions=req.num_questions,
            difficulty=req.difficulty,
            title=req.title,
            description=req.description,
        )

    @staticmethod
    def get_course_quizzes(db: Session, course_id: int, user: User) -> List[QuizResponse]:
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)
        quizzes = (
            db.query(Quiz)
            .filter(Quiz.course_id == course_id)
            .order_by(Quiz.created_at.desc())
            .all()
        )
        return [QuizResponse.model_validate(q) for q in quizzes]

    @staticmethod
    def get_quiz_by_id(db: Session, quiz_id: int, user: User) -> QuizResponse:
        quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài Quiz.")
        CourseService.get_course_by_id(db=db, course_id=quiz.course_id, user=user)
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

        # Enforce RBAC course enrollment
        CourseService.get_course_by_id(db=db, course_id=quiz.course_id, user=user)

        questions = (
            db.query(QuizQuestion)
            .filter(QuizQuestion.quiz_id == quiz_id)
            .order_by(QuizQuestion.question_index.asc(), QuizQuestion.id.asc())
            .all()
        )
        if not questions:
            raise HTTPException(status_code=400, detail="Bài Quiz không có câu hỏi.")

        # Normalize incoming answers (supports [{question_id, selected_option}] OR legacy [0, 1, -1])
        choice_by_qid: Dict[int, int] = {}
        if submit_req.answers and isinstance(submit_req.answers[0], QuizAnswerSubmissionItem):
            valid_question_ids = {question.id for question in questions}
            submitted_question_ids = set()
            for ans_item in submit_req.answers:
                assert isinstance(ans_item, QuizAnswerSubmissionItem)
                if ans_item.question_id not in valid_question_ids or ans_item.question_id in submitted_question_ids:
                    raise HTTPException(
                        status_code=422,
                        detail="Each submitted answer must reference a unique question in this quiz.",
                    )
                submitted_question_ids.add(ans_item.question_id)

                raw_opt = (ans_item.selected_option or "").strip().upper()
                if raw_opt in LETTER_TO_INDEX:
                    choice_by_qid[ans_item.question_id] = LETTER_TO_INDEX[raw_opt]
                elif raw_opt in ("0", "1", "2", "3"):
                    choice_by_qid[ans_item.question_id] = int(raw_opt)
                elif not raw_opt:
                    choice_by_qid[ans_item.question_id] = -1
                else:
                    raise HTTPException(
                        status_code=422,
                        detail="Selected option must be A, B, C, D, or empty.",
                    )
        else:
            for idx, q in enumerate(questions):
                raw_val = submit_req.answers[idx] if idx < len(submit_req.answers) else -1
                choice_by_qid[q.id] = int(raw_val) if isinstance(raw_val, int) else -1

        results: List[QuestionResultItem] = []
        score = 0
        unanswered_count = 0
        wrong_count = 0
        serialized_user_answers: List[dict] = []

        for idx, q in enumerate(questions, 1):
            user_choice = choice_by_qid.get(q.id, -1)
            is_unanswered = user_choice not in (0, 1, 2, 3)
            selected_letter = INDEX_TO_LETTER.get(user_choice) if not is_unanswered else None
            correct_letter = q.correct_option or INDEX_TO_LETTER.get(q.correct_option_index, "A")

            is_correct = (not is_unanswered) and (user_choice == q.correct_option_index)
            if is_correct:
                score += 1
            elif is_unanswered:
                unanswered_count += 1
            else:
                wrong_count += 1

            serialized_user_answers.append({
                "question_id": q.id,
                "selected_option": selected_letter,
                "selected_option_index": user_choice if not is_unanswered else -1,
            })

            results.append(
                QuestionResultItem(
                    question_id=q.id,
                    question_index=q.question_index or idx,
                    question_text=q.question_text,
                    options=q.options,
                    user_answer=user_choice if not is_unanswered else -1,
                    selected_option=selected_letter,
                    correct_answer=q.correct_option_index,
                    correct_option=correct_letter,
                    is_correct=is_correct,
                    is_unanswered=is_unanswered,
                    explanation=q.explanation,
                    topic=q.topic or "Kiến thức bài giảng",
                    source_document=q.source_document,
                    source_doc_name=q.source_document or "Tài liệu môn học",
                    source_document_id=q.source_document_id,
                    source_page=q.source_page,
                    source_page_number=q.source_page or 1,
                    source_snippet=q.source_snippet,
                )
            )

        total_q = len(questions)
        pct = round((score / total_q) * 100, 2)
        score_10 = round((score / total_q) * 10, 2)
        grade_label = StudyAdvisorService.compute_grade_label(score_10)

        study_advice = StudyAdvisorService.generate_study_advice(
            results=results,
            difficulty=quiz.difficulty or "mixed",
        )

        attempt = QuizAttempt(
            quiz_id=quiz_id,
            user_id=user.id,
            score=score,
            total_questions=total_q,
            score_scale_10=score_10,
            grade_label=grade_label,
            duration_seconds=submit_req.duration_seconds or 0,
            user_answers=serialized_user_answers,
            study_advice=study_advice.model_dump(),
        )
        db.add(attempt)
        db.flush()

        for r in results:
            db.add(
                QuizAttemptAnswer(
                    attempt_id=attempt.id,
                    question_id=r.question_id,
                    selected_option=r.selected_option,
                    selected_option_index=r.user_answer,
                    correct_option=r.correct_option,
                    is_correct=r.is_correct,
                )
            )

        db.commit()
        db.refresh(attempt)

        return QuizResultResponse(
            attempt_id=attempt.id,
            quiz_id=quiz.id,
            quiz_title=quiz.title,
            score=score,
            correct_count=score,
            wrong_count=wrong_count,
            unanswered_count=unanswered_count,
            total_questions=total_q,
            percentage=pct,
            score_scale_10=score_10,
            grade_label=grade_label,
            duration_seconds=attempt.duration_seconds or 0,
            study_advice=study_advice,
            results=results,
        )

    @staticmethod
    def get_attempt_detail(
        db: Session,
        attempt_id: str,
        user: User,
    ) -> QuizResultResponse:
        attempt = db.query(QuizAttempt).filter(QuizAttempt.id == attempt_id).first()
        if not attempt:
            raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử lượt làm bài.")

        quiz = db.query(Quiz).filter(Quiz.id == attempt.quiz_id).first()
        if not quiz:
            raise HTTPException(status_code=404, detail="Không tìm thấy đề Quiz gốc.")

        CourseService.get_course_by_id(db=db, course_id=quiz.course_id, user=user)
        role_name = user.role.name if user.role else "STUDENT"
        if role_name == "STUDENT" and attempt.user_id != user.id:
            raise HTTPException(status_code=403, detail="Bạn không có quyền xem lượt làm bài của sinh viên khác.")

        questions = (
            db.query(QuizQuestion)
            .filter(QuizQuestion.quiz_id == quiz.id)
            .order_by(QuizQuestion.question_index.asc(), QuizQuestion.id.asc())
            .all()
        )
        ans_rows = db.query(QuizAttemptAnswer).filter(QuizAttemptAnswer.attempt_id == attempt.id).all()
        ans_map = {a.question_id: a for a in ans_rows}

        # Fallback to user_answers JSON if legacy attempt
        legacy_map: Dict[int, int] = {}
        if not ans_map and isinstance(attempt.user_answers, list):
            for idx, item in enumerate(attempt.user_answers):
                if isinstance(item, dict) and "question_id" in item:
                    legacy_map[int(item["question_id"])] = int(item.get("selected_option_index", -1))
                elif isinstance(item, int) and idx < len(questions):
                    legacy_map[questions[idx].id] = item

        results: List[QuestionResultItem] = []
        wrong_count = 0
        unanswered_count = 0
        for idx, q in enumerate(questions, 1):
            a_row = ans_map.get(q.id)
            if a_row:
                u_idx = a_row.selected_option_index
                sel_opt = a_row.selected_option
                is_corr = a_row.is_correct
            else:
                u_idx = legacy_map.get(q.id, -1)
                sel_opt = INDEX_TO_LETTER.get(u_idx) if u_idx in (0, 1, 2, 3) else None
                is_corr = (u_idx == q.correct_option_index)

            is_unans = u_idx not in (0, 1, 2, 3)
            if not is_corr:
                if is_unans:
                    unanswered_count += 1
                else:
                    wrong_count += 1

            corr_letter = q.correct_option or INDEX_TO_LETTER.get(q.correct_option_index, "A")
            results.append(
                QuestionResultItem(
                    question_id=q.id,
                    question_index=q.question_index or idx,
                    question_text=q.question_text,
                    options=q.options,
                    user_answer=u_idx if not is_unans else -1,
                    selected_option=sel_opt,
                    correct_answer=q.correct_option_index,
                    correct_option=corr_letter,
                    is_correct=is_corr,
                    is_unanswered=is_unans,
                    explanation=q.explanation,
                    topic=q.topic or "Kiến thức bài giảng",
                    source_document=q.source_document,
                    source_doc_name=q.source_document or "Tài liệu môn học",
                    source_document_id=q.source_document_id,
                    source_page=q.source_page,
                    source_page_number=q.source_page or 1,
                    source_snippet=q.source_snippet,
                )
            )

        total_q = max(1, attempt.total_questions or len(questions))
        pct = round((attempt.score / total_q) * 100, 2)
        score_10 = attempt.score_scale_10 or round((attempt.score / total_q) * 10, 2)
        grade_label = attempt.grade_label or StudyAdvisorService.compute_grade_label(score_10)

        if attempt.study_advice:
            advice = StudyAdviceResponse.model_validate(attempt.study_advice)
        else:
            advice = StudyAdvisorService.generate_study_advice(results, difficulty=quiz.difficulty or "mixed")

        return QuizResultResponse(
            attempt_id=attempt.id,
            quiz_id=quiz.id,
            quiz_title=quiz.title,
            score=attempt.score,
            correct_count=attempt.score,
            wrong_count=wrong_count,
            unanswered_count=unanswered_count,
            total_questions=total_q,
            percentage=pct,
            score_scale_10=score_10,
            grade_label=grade_label,
            duration_seconds=attempt.duration_seconds or 0,
            study_advice=advice,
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
                detail="Chỉ Giảng viên tạo đề hoặc Admin mới có quyền chỉnh sửa bài Quiz.",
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

        course = db.query(Course).filter(Course.id == quiz.course_id).first()
        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and quiz.creator_id != user.id and (not course or course.creator_id != user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ người tạo đề, Giảng viên môn học hoặc Admin mới có quyền xóa bài Quiz.",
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

        CourseService.get_course_by_id(db=db, course_id=quiz.course_id, user=user)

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
                score_scale_10=att.score_scale_10 or round((att.score / max(1, att.total_questions)) * 10, 2),
                grade_label=att.grade_label or StudyAdvisorService.compute_grade_label(
                    att.score_scale_10 or round((att.score / max(1, att.total_questions)) * 10, 2)
                ),
                duration_seconds=att.duration_seconds or 0,
                study_advice=StudyAdviceResponse.model_validate(att.study_advice) if att.study_advice else None,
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
        CourseService.get_course_by_id(db=db, course_id=course_id, user=user)

        role_name = user.role.name if user.role else "STUDENT"
        query = (
            db.query(QuizAttempt)
            .join(Quiz, QuizAttempt.quiz_id == Quiz.id)
            .filter(Quiz.course_id == course_id)
        )
        if role_name == "STUDENT":
            query = query.filter(QuizAttempt.user_id == user.id)
        attempts = query.order_by(QuizAttempt.completed_at.desc()).all()

        return [
            QuizAttemptResponse(
                id=att.id,
                quiz_id=att.quiz_id,
                quiz_title=att.quiz.title if att.quiz else "Bài Quiz",
                score=att.score,
                total_questions=att.total_questions,
                percentage=round((att.score / max(1, att.total_questions)) * 100, 2),
                score_scale_10=att.score_scale_10 or round((att.score / max(1, att.total_questions)) * 10, 2),
                grade_label=att.grade_label or StudyAdvisorService.compute_grade_label(
                    att.score_scale_10 or round((att.score / max(1, att.total_questions)) * 10, 2)
                ),
                duration_seconds=att.duration_seconds or 0,
                study_advice=StudyAdviceResponse.model_validate(att.study_advice) if att.study_advice else None,
                completed_at=att.completed_at,
            )
            for att in attempts
        ]
