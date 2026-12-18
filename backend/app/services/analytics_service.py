from collections import defaultdict
from typing import Dict, Any, List
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.course import CourseEnrollment
from app.models.document import Document, DocumentStatus
from app.models.chat import ChatSession, ChatMessage
from app.models.quiz import Quiz, QuizAttempt, QuizAttemptAnswer
from app.models.role import Role
from app.models.user import User
from app.services.course_service import CourseService


class AnalyticsService:
    @staticmethod
    def get_course_analytics(db: Session, course_id: int, user: User) -> Dict[str, Any]:
        course = CourseService.get_course_by_id(db=db, course_id=course_id, user=user)
        role_name = user.role.name if user.role else "STUDENT"
        is_class_scope = role_name in ("ADMIN", "LECTURER")

        # 1. Documents & Students stats
        total_students = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == course_id).count()
        docs = db.query(Document).filter(Document.course_id == course_id).all()
        total_documents = len(docs)
        indexed_documents = sum(1 for d in docs if d.status == DocumentStatus.INDEXED)
        total_chunks = sum(d.total_chunks or 0 for d in docs if d.status == DocumentStatus.INDEXED)

        # 2. Chat engagement stats
        chat_q = db.query(ChatSession).filter(ChatSession.course_id == course_id)
        if not is_class_scope:
            chat_q = chat_q.filter(ChatSession.user_id == user.id)
        sessions = chat_q.all()
        session_ids = [s.id for s in sessions]
        total_chat_sessions = len(sessions)
        total_chat_messages = (
            db.query(ChatMessage).filter(ChatMessage.session_id.in_(session_ids)).count()
            if session_ids
            else 0
        )

        # 3. Quizzes & Attempts stats (class scope only includes Lecturer/Admin assigned quizzes)
        quiz_q = (
            db.query(Quiz)
            .join(User, Quiz.creator_id == User.id)
            .join(Role, User.role_id == Role.id)
            .filter(Quiz.course_id == course_id)
        )
        if is_class_scope:
            quiz_q = quiz_q.filter(Role.name.in_(["LECTURER", "ADMIN"]))
        else:
            quiz_q = quiz_q.filter(or_(Role.name.in_(["LECTURER", "ADMIN"]), Quiz.creator_id == user.id))
        quizzes = quiz_q.all()
        quiz_ids = [q.id for q in quizzes]
        total_quizzes = len(quizzes)

        attempts: List[QuizAttempt] = []
        if quiz_ids:
            att_q = (
                db.query(QuizAttempt)
                .options(joinedload(QuizAttempt.user), joinedload(QuizAttempt.quiz))
                .filter(QuizAttempt.quiz_id.in_(quiz_ids))
            )
            if not is_class_scope:
                att_q = att_q.filter(QuizAttempt.user_id == user.id)
            attempts = att_q.order_by(QuizAttempt.completed_at.asc()).all()

        total_attempts = len(attempts)
        scores_10 = [
            round(att.score_scale_10 if att.score_scale_10 is not None else (att.score / max(1, att.total_questions)) * 10, 2)
            for att in attempts
        ]
        avg_score_10 = round(sum(scores_10) / len(scores_10), 2) if scores_10 else 0.0
        pass_count = sum(1 for s in scores_10 if s >= 5.0)
        pass_rate_pct = round((pass_count / len(scores_10)) * 100, 1) if scores_10 else 0.0

        # 4. Grade Distribution Buckets
        buckets = {
            "Xuất sắc (8.5–10)": 0,
            "Khá (7.0–8.4)": 0,
            "Trung bình (5.0–6.9)": 0,
            "Cần ôn tập (< 5.0)": 0,
        }
        for s in scores_10:
            if s >= 8.5:
                buckets["Xuất sắc (8.5–10)"] += 1
            elif s >= 7.0:
                buckets["Khá (7.0–8.4)"] += 1
            elif s >= 5.0:
                buckets["Trung bình (5.0–6.9)"] += 1
            else:
                buckets["Cần ôn tập (< 5.0)"] += 1

        grade_distribution = [
            {"label": "Xuất sắc (8.5–10)", "count": buckets["Xuất sắc (8.5–10)"], "tone": "success"},
            {"label": "Khá (7.0–8.4)", "count": buckets["Khá (7.0–8.4)"], "tone": "primary"},
            {"label": "Trung bình (5.0–6.9)", "count": buckets["Trung bình (5.0–6.9)"], "tone": "warning"},
            {"label": "Cần ôn tập (< 5.0)", "count": buckets["Cần ôn tập (< 5.0)"], "tone": "danger"},
        ]

        # 5. Aggregated Weak Topics across attempts (from QuizAttemptAnswer -> QuizQuestion)
        topic_stats: Dict[str, Dict[str, Any]] = {}
        attempt_ids = [a.id for a in attempts]
        if attempt_ids:
            ans_rows = (
                db.query(QuizAttemptAnswer)
                .options(joinedload(QuizAttemptAnswer.question))
                .filter(QuizAttemptAnswer.attempt_id.in_(attempt_ids))
                .all()
            )
            for row in ans_rows:
                q = row.question
                if not q:
                    continue
                t_name = (q.topic or "Kiến thức bài giảng").strip()
                if t_name not in topic_stats:
                    topic_stats[t_name] = {
                        "topic": t_name,
                        "wrong_count": 0,
                        "total_count": 0,
                        "source_doc_name": q.source_document or "Tài liệu môn học",
                        "source_page_number": q.source_page or 1,
                    }
                topic_stats[t_name]["total_count"] += 1
                if not row.is_correct:
                    topic_stats[t_name]["wrong_count"] += 1

        top_weak_topics = sorted(
            [
                {
                    **st,
                    "error_rate_pct": round((st["wrong_count"] / max(1, st["total_count"])) * 100, 1),
                }
                for st in topic_stats.values()
                if st["wrong_count"] > 0
            ],
            key=lambda x: (x["wrong_count"], x["error_rate_pct"]),
            reverse=True,
        )[:6]

        # 6. Recent Score Trend (last 12 attempts)
        recent_attempts_trend = [
            {
                "attempt_id": att.id,
                "quiz_title": att.quiz.title if att.quiz else "Bài kiểm tra",
                "student_name": att.user.full_name if att.user else "Sinh viên",
                "score": att.score,
                "total_questions": att.total_questions,
                "score_scale_10": round(
                    att.score_scale_10 if att.score_scale_10 is not None else (att.score / max(1, att.total_questions)) * 10,
                    2,
                ),
                "percentage": round((att.score / max(1, att.total_questions)) * 100, 1),
                "completed_at": att.completed_at.isoformat() if att.completed_at else "",
            }
            for att in attempts[-12:]
        ]

        # 7. Per-student progress breakdown (for Lecturer/Admin)
        student_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"scores": [], "name": "", "email": ""})
        for att in attempts:
            uid = str(att.user_id)
            s10 = round(
                att.score_scale_10 if att.score_scale_10 is not None else (att.score / max(1, att.total_questions)) * 10,
                2,
            )
            student_map[uid]["scores"].append(s10)
            student_map[uid]["name"] = att.user.full_name if att.user else "Sinh viên"
            student_map[uid]["email"] = att.user.email if att.user else ""

        student_progress = sorted(
            [
                {
                    "user_id": uid,
                    "student_name": info["name"],
                    "email": info["email"],
                    "attempts_count": len(info["scores"]),
                    "avg_score_10": round(sum(info["scores"]) / len(info["scores"]), 2),
                    "best_score_10": max(info["scores"]),
                }
                for uid, info in student_map.items()
            ],
            key=lambda x: x["avg_score_10"],
            reverse=True,
        )

        return {
            "scope": "class" if is_class_scope else "personal",
            "course_id": course.id,
            "course_code": course.course_code,
            "course_title": course.title,
            "overview": {
                "total_students": total_students,
                "total_documents": total_documents,
                "indexed_documents": indexed_documents,
                "total_chunks": total_chunks,
                "total_quizzes": total_quizzes,
                "total_attempts": total_attempts,
                "avg_score_10": avg_score_10,
                "pass_rate_pct": pass_rate_pct,
                "total_chat_sessions": total_chat_sessions,
                "total_chat_messages": total_chat_messages,
            },
            "grade_distribution": grade_distribution,
            "top_weak_topics": top_weak_topics,
            "recent_attempts_trend": recent_attempts_trend,
            "student_progress": student_progress,
        }
