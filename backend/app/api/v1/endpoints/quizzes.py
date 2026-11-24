from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.quiz import (
    PracticeQuizGenerateRequest,
    QuizGenerateRequest,
    QuizResponse,
    QuizSubmitRequest,
    QuizUpdate,
    QuizResultResponse,
    QuizAttemptResponse,
)
from app.services.quiz_service import QuizService
from app.core.rbac import get_current_active_user, require_roles

router = APIRouter()


@router.post("/quizzes/generate", response_model=QuizResponse, status_code=status.HTTP_201_CREATED)
def generate_practice_quiz_20_to_30(
    req: PracticeQuizGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Generate a 20-30 question Practice Quiz strictly from selected INDEXED documents
    using stratified chunk sampling and 10-question batch generation.
    """
    return QuizService.generate_practice_quiz_strict(
        db=db,
        req=req,
        user=current_user,
    )


@router.post("/courses/{course_id}/quizzes/generate", response_model=QuizResponse, status_code=status.HTTP_201_CREATED)
def generate_quiz_from_materials(
    course_id: int,
    req: QuizGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Course-scoped Practice Quiz Generator.
    """
    return QuizService.generate_quiz(
        db=db,
        course_id=course_id,
        req=req,
        user=current_user,
    )


@router.get("/courses/{course_id}/quizzes", response_model=List[QuizResponse])
def list_quizzes(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    List all available quizzes in a course.
    """
    return QuizService.get_course_quizzes(db=db, course_id=course_id, user=current_user)


@router.get("/quizzes/{quiz_id}", response_model=QuizResponse)
def get_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get quiz questions for practicing (student-safe: omits answer keys).
    """
    return QuizService.get_quiz_by_id(db=db, quiz_id=quiz_id, user=current_user)


@router.post("/quizzes/{quiz_id}/submit", response_model=QuizResultResponse)
def submit_quiz_attempt(
    quiz_id: int,
    submit_req: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Submit answers, perform server-side grading (score/10 & classification),
    persist QuizAttempt + QuizAttemptAnswer records, and return personalized Study Advice.
    """
    return QuizService.submit_attempt(
        db=db,
        quiz_id=quiz_id,
        submit_req=submit_req,
        user=current_user,
    )


@router.get("/quiz-attempts/{attempt_id}", response_model=QuizResultResponse)
def get_quiz_attempt_detail(
    attempt_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Review full results, per-question explanations, and personalized study advice of a past attempt.
    """
    return QuizService.get_attempt_detail(db=db, attempt_id=attempt_id, user=current_user)


@router.put("/quizzes/{quiz_id}", response_model=QuizResponse)
def update_quiz_details(
    quiz_id: int,
    req: QuizUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    return QuizService.update_quiz(db=db, quiz_id=quiz_id, req=req, user=current_user)


@router.delete("/quizzes/{quiz_id}")
def delete_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return QuizService.delete_quiz(db=db, quiz_id=quiz_id, user=current_user)


@router.get("/quizzes/{quiz_id}/attempts", response_model=List[QuizAttemptResponse])
def get_quiz_attempts(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return QuizService.get_quiz_attempts(db=db, quiz_id=quiz_id, user=current_user)


@router.get("/courses/{course_id}/quiz-attempts", response_model=List[QuizAttemptResponse])
def get_course_quiz_attempts(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return QuizService.get_course_attempts(db=db, course_id=course_id, user=current_user)
