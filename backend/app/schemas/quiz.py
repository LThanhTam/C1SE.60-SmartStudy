from datetime import datetime
from typing import List, Optional, Literal, Union, Dict, Any
from pydantic import BaseModel, ConfigDict, Field, field_validator, computed_field


DifficultyType = Literal["easy", "medium", "hard", "mixed"]
OptionLetter = Literal["A", "B", "C", "D"]


class PracticeQuizGenerateRequest(BaseModel):
    """
    Strict schema for POST /api/v1/quizzes/generate (20-30 questions).
    """
    course_id: int = Field(..., ge=1)
    selected_document_ids: List[int] = Field(..., min_length=1, description="Must select >= 1 indexed document")
    num_questions: int = Field(20, ge=20, le=30, description="Strictly 20 <= num_questions <= 30")
    difficulty: DifficultyType = Field("mixed")
    title: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None


class QuizGenerateRequest(BaseModel):
    """
    Course-scoped quiz generation schema for POST /api/v1/courses/{course_id}/quizzes/generate.
    """
    title: str = Field("Đề ôn tập trắc nghiệm AI", min_length=2, max_length=255)
    description: Optional[str] = None
    num_questions: int = Field(20, ge=1, le=30)
    difficulty: DifficultyType = Field("mixed")
    document_ids: Optional[List[int]] = None
    selected_document_ids: Optional[List[int]] = None


class GeneratedQuestionSchema(BaseModel):
    """
    Strict Pydantic validator for every generated quiz question.
    """
    question_index: int = Field(..., ge=1)
    question_text: str = Field(..., min_length=8)
    options: List[str] = Field(..., min_length=4, max_length=4)
    correct_option: OptionLetter
    explanation: str = Field(..., min_length=5)
    topic: str = Field(..., min_length=2)
    source_doc_name: str = Field(..., min_length=1)
    source_document_id: int = Field(..., ge=0)
    source_page_number: int = Field(..., ge=1)
    source_snippet: Optional[str] = None

    @field_validator("options")
    @classmethod
    def validate_four_distinct_options(cls, v: List[str]) -> List[str]:
        if len(v) != 4:
            raise ValueError("Mỗi câu hỏi bắt buộc có đúng 4 đáp án A, B, C, D.")
        cleaned = [opt.strip() for opt in v]
        if any(not opt for opt in cleaned):
            raise ValueError("Nội dung các đáp án không được để trống.")
        normalized = [opt.lower() for opt in cleaned]
        if len(set(normalized)) != 4:
            raise ValueError("4 đáp án A, B, C, D không được trùng lặp nhau.")
        return cleaned

    @property
    def correct_option_index(self) -> int:
        return {"A": 0, "B": 1, "C": 2, "D": 3}[self.correct_option]


class QuizQuestionResponse(BaseModel):
    """
    Student-safe question schema returned before submission (does NOT leak correct_option).
    """
    id: int
    quiz_id: int
    question_index: int = 1
    question_text: str
    options: List[str]
    topic: str = "Kiến thức bài giảng"
    source_document: Optional[str] = None
    source_document_id: Optional[int] = None
    source_page: Optional[int] = None
    source_snippet: Optional[str] = None

    @computed_field
    @property
    def source_doc_name(self) -> str:
        return self.source_document or "Tài liệu môn học"

    @computed_field
    @property
    def source_page_number(self) -> int:
        return self.source_page or 1

    model_config = ConfigDict(from_attributes=True)


class QuizResponse(BaseModel):
    id: int
    course_id: int
    creator_id: str
    creator_role: Optional[str] = None
    creator_name: Optional[str] = None
    is_assigned: bool = False
    attempts_count: int = 0
    title: str
    description: Optional[str] = None
    difficulty: str = "mixed"
    selected_document_ids: Optional[List[int]] = None
    total_questions: int
    created_at: datetime
    questions: Optional[List[QuizQuestionResponse]] = []

    model_config = ConfigDict(from_attributes=True)


class QuizUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None


class QuizAnswerSubmissionItem(BaseModel):
    question_id: int
    selected_option: Optional[str] = None  # "A" | "B" | "C" | "D" | None


class QuizSubmitRequest(BaseModel):
    answers: Union[List[QuizAnswerSubmissionItem], List[int]] = Field(
        default_factory=list,
        description="Array of {question_id, selected_option} OR legacy positional option indices",
    )
    duration_seconds: Optional[int] = Field(0, ge=0)


class WeakTopicItem(BaseModel):
    topic: str
    priority: Literal["Cao", "Trung bình"]
    wrong_count: int
    total_count: int
    error_ratio_text: str
    documents_and_pages: List[str]
    pages_detail: List[Dict[str, Any]] = []
    action_tip: str
    suggested_prompt: str


class StudyAdviceResponse(BaseModel):
    is_perfect_score: bool = False
    overall_summary: str
    mastered_topics: List[str] = []
    weak_topics: List[WeakTopicItem] = []
    next_steps: List[str] = []


class QuestionResultItem(BaseModel):
    question_id: int
    question_index: int = 1
    question_text: str
    options: List[str]
    user_answer: int  # 0..3 or -1 if unanswered
    selected_option: Optional[str] = None  # "A"|"B"|"C"|"D"|None
    correct_answer: int  # 0..3
    correct_option: OptionLetter
    is_correct: bool
    is_unanswered: bool = False
    explanation: str
    topic: str = "Kiến thức bài giảng"
    source_document: Optional[str] = None
    source_doc_name: str = "Tài liệu môn học"
    source_document_id: Optional[int] = None
    source_page: Optional[int] = None
    source_page_number: int = 1
    source_snippet: Optional[str] = None


class QuizResultResponse(BaseModel):
    attempt_id: str
    quiz_id: int
    quiz_title: Optional[str] = None
    score: int
    correct_count: int
    wrong_count: int
    unanswered_count: int
    total_questions: int
    percentage: float
    score_scale_10: float
    grade_label: str
    duration_seconds: int = 0
    study_advice: StudyAdviceResponse
    results: List[QuestionResultItem]


class QuizAttemptResponse(BaseModel):
    id: str
    quiz_id: int
    quiz_title: str
    user_id: Optional[str] = None
    student_name: Optional[str] = None
    student_email: Optional[str] = None
    student_mssv: Optional[str] = None
    score: int
    total_questions: int
    percentage: float
    score_scale_10: float = 0.0
    grade_label: str = "Cần ôn tập kỹ"
    duration_seconds: Optional[int] = 0
    study_advice: Optional[StudyAdviceResponse] = None
    completed_at: datetime

    model_config = ConfigDict(from_attributes=True)
