import os
import shutil
import random
import string
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.course import Course, CourseEnrollment
from app.models.document import Document
from app.models.user import User
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse
from app.rag.vector_store import get_vector_store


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

        code = generate_enrollment_code()
        while db.query(Course).filter(Course.enrollment_code == code).first():
            code = generate_enrollment_code()

        course = Course(
            course_code=course_in.course_code,
            title=course_in.title,
            description=course_in.description,
            semester=course_in.semester or "Học kỳ 1 - 2026",
            enrollment_code=code,
            creator_id=creator_id,
        )
        db.add(course)
        db.commit()
        db.refresh(course)
        return CourseResponse.model_validate(course)

    @staticmethod
    def get_user_courses(db: Session, user: User) -> List[CourseResponse]:
        role_name = user.role.name if user.role else "STUDENT"
        if role_name == "ADMIN":
            courses = db.query(Course).all()
        elif role_name == "LECTURER":
            courses = db.query(Course).filter(Course.creator_id == user.id).all()
        else:
            # Student: find enrolled courses
            enrolled_ids = [e.course_id for e in db.query(CourseEnrollment).filter(CourseEnrollment.user_id == user.id).all()]
            courses = db.query(Course).filter(Course.id.in_(enrolled_ids)).all() if enrolled_ids else []

        results = []
        for c in courses:
            resp = CourseResponse.model_validate(c)
            resp.total_students = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == c.id).count()
            resp.total_documents = db.query(Document).filter(Document.course_id == c.id).count()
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
    def enroll_student(db: Session, enrollment_code: str, user_id: str) -> CourseResponse:
        course = db.query(Course).filter(Course.enrollment_code == enrollment_code.strip().upper()).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mã tham gia môn học không chính xác."
            )

        # Check if already enrolled
        existing = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course.id,
            CourseEnrollment.user_id == user_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bạn đã tham gia môn học này rồi."
            )

        enrollment = CourseEnrollment(course_id=course.id, user_id=user_id)
        db.add(enrollment)
        db.commit()
        return CourseResponse.model_validate(course)

    @staticmethod
    def delete_course(db: Session, course_id: int, user: User) -> None:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        role_name = user.role.name if user.role else "STUDENT"
        if role_name != "ADMIN" and course.creator_id != user.id:
            raise HTTPException(status_code=403, detail="Chỉ Giảng viên tạo môn hoặc Admin mới có quyền xóa môn học.")

        # 1. Cleanup vector store for this course
        try:
            get_vector_store().delete_by_course(course_id=course_id)
        except Exception:
            pass

        # 2. Cleanup physical uploaded files
        course_dir = os.path.join(settings.UPLOAD_DIR, f"course_{course_id}")
        if os.path.exists(course_dir):
            try:
                shutil.rmtree(course_dir)
            except OSError:
                pass

        # 3. Delete database record
        db.delete(course)
        db.commit()

    @staticmethod
    def get_enrolled_students(db: Session, course_id: int, user: User) -> List[Dict[str, Any]]:
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

        enrollments = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == course_id).all()
        results = []
        for idx, e in enumerate(enrollments, 1):
            u = e.user
            if not u:
                continue
            mssv = u.email.split("@")[0]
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
