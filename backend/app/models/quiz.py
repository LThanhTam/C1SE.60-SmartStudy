import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, Boolean, String, Text, DateTime, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    creator_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    difficulty = Column(String(20), default="mixed", nullable=False)
    selected_document_ids = Column(JSON, default=list, nullable=True)
    total_questions = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    course = relationship("Course", back_populates="quizzes")
    creator = relationship("User")
    questions = relationship(
        "QuizQuestion",
        back_populates="quiz",
        cascade="all, delete-orphan",
        order_by="QuizQuestion.question_index",
    )
    attempts = relationship("QuizAttempt", back_populates="quiz", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    question_index = Column(Integer, default=1, nullable=False)
    question_text = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # Exact 4 strings [optA, optB, optC, optD]
    correct_option_index = Column(Integer, nullable=False)  # 0, 1, 2, 3
    correct_option = Column(String(4), default="A", nullable=False)  # "A" | "B" | "C" | "D"
    explanation = Column(Text, nullable=False)
    topic = Column(String(255), default="Kiến thức trọng tâm bài giảng", nullable=False)
    source_document = Column(String(255), nullable=True)
    source_document_id = Column(Integer, nullable=True)
    source_page = Column(Integer, nullable=True)
    source_snippet = Column(Text, nullable=True)

    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    score = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    score_scale_10 = Column(Float, default=0.0, nullable=False)
    grade_label = Column(String(50), default="Cần ôn tập kỹ", nullable=False)
    duration_seconds = Column(Integer, default=0, nullable=True)
    user_answers = Column(JSON, nullable=False)
    study_advice = Column(JSON, nullable=True)

    completed_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    quiz = relationship("Quiz", back_populates="attempts")
    user = relationship("User")
    attempt_answers = relationship(
        "QuizAttemptAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan",
    )


class QuizAttemptAnswer(Base):
    __tablename__ = "quiz_attempt_answers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    attempt_id = Column(String(36), ForeignKey("quiz_attempts.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("quiz_questions.id"), nullable=False, index=True)
    selected_option = Column(String(4), nullable=True)  # "A" | "B" | "C" | "D" | None
    selected_option_index = Column(Integer, default=-1, nullable=False)
    correct_option = Column(String(4), nullable=False)
    is_correct = Column(Boolean, default=False, nullable=False)

    attempt = relationship("QuizAttempt", back_populates="attempt_answers")
    question = relationship("QuizQuestion")

    __table_args__ = (
        UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question_answer"),
    )
