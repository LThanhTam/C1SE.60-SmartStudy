from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class QuizGenerateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    num_questions: int = Field(5, ge=1, le=20)
    document_ids: Optional[List[int]] = None


class QuizQuestionResponse(BaseModel):
    id: int
    quiz_id: int
    question_text: str
    options: List[str]
    explanation: Optional[str] = None
    source_document: Optional[str] = None
    source_page: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class QuizQuestionStudentView(BaseModel):
    id: int
    question_text: str
    options: List[str]


class QuizResponse(BaseModel):
    id: int
    course_id: int
    creator_id: str
    title: str
    description: Optional[str] = None
    total_questions: int
    created_at: datetime
    questions: Optional[List[QuizQuestionResponse]] = []

    model_config = ConfigDict(from_attributes=True)


class QuizUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None


class QuizSubmitRequest(BaseModel):
    answers: List[int] = Field(..., description="Chosen option indices (0, 1, 2, or 3) in order of questions")
    duration_seconds: Optional[int] = Field(0, description="Duration in seconds taken to complete the quiz")


class QuestionResultItem(BaseModel):
    question_id: int
    question_text: str
    options: List[str]
    user_answer: int
    correct_answer: int
    is_correct: bool
    explanation: str
    source_document: Optional[str] = None
    source_page: Optional[int] = None


class QuizResultResponse(BaseModel):
    attempt_id: str
    quiz_id: int
    score: int
    total_questions: int
    percentage: float
    duration_seconds: Optional[int] = 0
    results: List[QuestionResultItem]


class QuizAttemptResponse(BaseModel):
    id: str
    quiz_id: int
    quiz_title: str
    score: int
    total_questions: int
    percentage: float
    duration_seconds: Optional[int] = 0
    completed_at: datetime

    model_config = ConfigDict(from_attributes=True)
