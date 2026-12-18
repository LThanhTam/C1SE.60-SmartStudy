import logging
import os
import re
import shutil
import random
import string
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models.course import Course, CourseEnrollment
from app.models.document import Document
from app.models.user import User
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse, CourseCodeVerifyResponse
from app.rag.vector_store import get_vector_store

logger = logging.getLogger(__name__)


def generate_enrollment_code(length: int = 6) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))


class CourseService:
    @staticmethod
    def create_course(db: Session, course_in: CourseCreate, creator_id: str) -> CourseResponse:
        # Check course code unique
        existing = db.query(Course).filter(Course.course_code == course_in.course_code).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Mã môn học '{course_in.course_code}' đã tồn tại trong hệ thống."
            )

        course = None
        for _ in range(5):
            code = generate_enrollment_code()
            while db.query(Course).filter(Course.enrollment_code == code).first():
                code = generate_enrollment_code()

            candidate = Course(
                course_code=course_in.course_code,
                title=course_in.title,
                description=course_in.description,
                semester=course_in.semester or "Học kỳ 1 - 2026",
                enrollment_code=code,
                creator_id=creator_id,
            )
            db.add(candidate)
            try:
                db.commit()
                db.refresh(candidate)
                course = candidate
                break
            except IntegrityError:
                db.rollback()
                if db.query(Course).filter(Course.course_code == course_in.course_code).first():
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Mã môn học '{course_in.course_code}' đã tồn tại trong hệ thống.",
                    )
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Không thể khởi tạo mã ghi danh duy nhất cho môn học. Vui lòng thử lại.",
            )
        return CourseResponse.model_validate(course)

    @staticmethod
    def get_user_courses(db: Session, user: User) -> List[CourseResponse]:
        role_name = (user.role.name if user.role else "STUDENT").strip().upper()
        creator_loader = joinedload(Course.creator).joinedload(User.role)
        if role_name == "ADMIN":
            courses = db.query(Course).options(creator_loader).order_by(Course.id.asc()).all()
        elif role_name == "LECTURER":
            courses = (
                db.query(Course)
                .options(creator_loader)
                .filter(Course.creator_id == user.id)
                .order_by(Course.id.asc())
                .all()
            )
        else:
            # Student: STRICTLY return only courses where this student has a CourseEnrollment row
            courses = (
                db.query(Course)
                .options(creator_loader)
                .join(CourseEnrollment, CourseEnrollment.course_id == Course.id)
                .filter(CourseEnrollment.user_id == user.id)
                .order_by(Course.id.asc())
                .all()
            )

        if not courses:
            return []

        course_ids = [c.id for c in courses]
        student_counts = dict(
            db.query(CourseEnrollment.course_id, func.count(CourseEnrollment.id))
            .filter(CourseEnrollment.course_id.in_(course_ids))
            .group_by(CourseEnrollment.course_id)
            .all()
        )
        doc_counts = dict(
            db.query(Document.course_id, func.count(Document.id))
            .filter(Document.course_id.in_(course_ids))
            .group_by(Document.course_id)
            .all()
        )

        results = []
        for c in courses:
            resp = CourseResponse.model_validate(c)
            resp.total_students = int(student_counts.get(c.id, 0))
            resp.total_documents = int(doc_counts.get(c.id, 0))
            results.append(resp)
        return results

    @staticmethod
    def get_course_by_id(db: Session, course_id: int, user: User) -> Course:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy môn học yêu cầu."
            )

        # Check access permission
        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            is_enrolled = db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course_id,
                CourseEnrollment.user_id == user.id
            ).first()
            if not is_enrolled:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Bạn chưa tham gia môn học này. Vui lòng nhập mã tham gia."
                )
        return course

    @staticmethod
    def _resolve_course_by_enrollment_code(db: Session, enrollment_code: str) -> Course:
        normalized = (enrollment_code or "").strip().upper()
        if not normalized:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vui lòng nhập Mã ghi danh 6 ký tự do Giảng viên cung cấp.",
            )

        course = db.query(Course).filter(func.upper(Course.enrollment_code) == normalized).first()
        if not course:
            # Detect if student mistakenly typed a course_code (e.g. CMU-SE 433 or CMUSE450)
            compact_input = re.sub(r"[\s\-_]+", "", normalized)
            course_codes = [row[0] for row in db.query(Course.course_code).all()]
            matched_by_course_code = any(
                (code or "").strip().upper() == normalized
                or re.sub(r"[\s\-_]+", "", (code or "").strip().upper()) == compact_input
                for code in course_codes
            )
            if matched_by_course_code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Bạn đang nhập Mã môn học. Vui lòng nhập Mã ghi danh 6 ký tự do Giảng viên cung cấp (Ví dụ: SS450A).",
                )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mã ghi danh không chính xác. Vui lòng kiểm tra lại với Giảng viên.",
            )
        return course

    @staticmethod
    def verify_enrollment_code(db: Session, enrollment_code: str) -> CourseCodeVerifyResponse:
        course = CourseService._resolve_course_by_enrollment_code(db=db, enrollment_code=enrollment_code)
        return CourseCodeVerifyResponse(
            valid=True,
            enrollment_code=course.enrollment_code,
            course_code=course.course_code,
            title=course.title,
            semester=course.semester,
        )

    @staticmethod
    def enroll_student(db: Session, enrollment_code: str, user_id: str) -> CourseResponse:
        course = CourseService._resolve_course_by_enrollment_code(db=db, enrollment_code=enrollment_code)

        # Check if already enrolled
        existing = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course.id,
            CourseEnrollment.user_id == user_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bạn đã tham gia môn học này rồi."
            )

        enrollment = CourseEnrollment(course_id=course.id, user_id=user_id)
        db.add(enrollment)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Bạn đã tham gia môn học này rồi."
            )
        return CourseService._build_course_response(db, course)

    @staticmethod
    def delete_course(db: Session, course_id: int, user: User) -> None:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(status_code=403, detail="Chỉ Giảng viên tạo môn hoặc Admin mới có quyền xóa môn học.")

        course_dir = os.path.join(settings.UPLOAD_DIR, f"course_{course_id}")

        # 1. Commit DB deletion first so failures never leave orphan rows with missing disk/vector data
        db.delete(course)
        db.commit()

        # 2. Cleanup vector store for this course
        try:
            get_vector_store().delete_by_course(course_id=course_id)
        except Exception as exc:
            logger.warning("ChromaDB delete_by_course failed for course %s: %s", course_id, exc)

        # 3. Cleanup physical uploaded files
        if os.path.exists(course_dir):
            try:
                shutil.rmtree(course_dir)
            except OSError as exc:
                logger.warning("Failed to remove directory %s: %s", course_dir, exc)

    @staticmethod
    def get_enrolled_students(db: Session, course_id: int, user: User) -> List[Dict[str, Any]]:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy môn học yêu cầu.",
            )

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên phụ trách môn học hoặc Quản trị viên mới có quyền xem danh sách sinh viên.",
            )

        enrollments = (
            db.query(CourseEnrollment)
            .options(joinedload(CourseEnrollment.user).joinedload(User.role))
            .filter(CourseEnrollment.course_id == course_id)
            .all()
        )
        results = []
        for idx, e in enumerate(enrollments, 1):
            u = e.user
            if not u:
                continue
            mssv = (u.student_code or "").strip() or u.email.split("@")[0]
            role_label = u.role.name if u.role else "STUDENT"
            results.append({
                "id": str(u.id),
                "mssv": mssv,
                "name": u.full_name,
                "email": u.email,
                "role": role_label,
                "date": e.enrolled_at.strftime("%d/%m/%Y") if e.enrolled_at else "01/09/2026",
                "status": "Đang học" if u.is_active else "Bị khóa"
            })
        return results

    @staticmethod
    def _build_course_response(db: Session, course: Course) -> CourseResponse:
        resp = CourseResponse.model_validate(course)
        resp.total_students = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == course.id).count()
        resp.total_documents = db.query(Document).filter(Document.course_id == course.id).count()
        return resp

    @staticmethod
    def update_course(db: Session, course_id: int, course_in: CourseUpdate, user: User) -> CourseResponse:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên tạo môn hoặc Admin mới có quyền chỉnh sửa môn học.",
            )

        if course_in.title is not None and course_in.title.strip():
            course.title = course_in.title.strip()
        if course_in.description is not None:
            course.description = course_in.description.strip()
        if course_in.semester is not None and course_in.semester.strip():
            course.semester = course_in.semester.strip()

        db.commit()
        db.refresh(course)
        return CourseService._build_course_response(db, course)

    @staticmethod
    def regenerate_enrollment_code(db: Session, course_id: int, user: User) -> CourseResponse:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên tạo môn hoặc Admin mới có quyền tạo lại mã ghi danh.",
            )

        for _ in range(5):
            new_code = generate_enrollment_code()
            while db.query(Course).filter(Course.enrollment_code == new_code).first():
                new_code = generate_enrollment_code()

            course.enrollment_code = new_code
            try:
                db.commit()
                db.refresh(course)
                return CourseService._build_course_response(db, course)
            except IntegrityError:
                db.rollback()
                course = db.query(Course).filter(Course.id == course_id).first()
                if not course:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy môn học.")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Không thể tạo mã ghi danh mới duy nhất. Vui lòng thử lại.",
        )

    @staticmethod
    def remove_enrolled_student(db: Session, course_id: int, student_id: str, user: User) -> dict:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Chỉ Giảng viên phụ trách hoặc Admin mới có quyền xóa sinh viên khỏi lớp.",
            )

        enrollment = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course_id,
            CourseEnrollment.user_id == student_id,
        ).first()
        if not enrollment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sinh viên không có trong danh sách ghi danh của môn học.")

        db.delete(enrollment)
        db.commit()
        return {"status": "success", "message": "Đã xóa sinh viên khỏi môn học."}
