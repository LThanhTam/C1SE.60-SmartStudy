from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse, CourseEnroll, CourseCodeVerifyResponse
from app.services.course_service import CourseService
from app.services.analytics_service import AnalyticsService
from app.core.rbac import get_current_active_user, require_roles

router = APIRouter()


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_course(
    course_in: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Create a new course (Lecturer or Admin).
    """
    return CourseService.create_course(db=db, course_in=course_in, creator_id=current_user.id)


@router.get("/", response_model=List[CourseResponse])
@router.get("", response_model=List[CourseResponse], include_in_schema=False)
def get_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get all courses accessible by current user.
    """
    return CourseService.get_user_courses(db=db, user=current_user)


@router.post("/verify-code", response_model=CourseCodeVerifyResponse)
def verify_enrollment_code(
    enroll_in: CourseEnroll,
    db: Session = Depends(get_db),
):
    """
    Public endpoint for Landing Page EnrollModal to validate a 6-character enrollment code before login.
    """
    return CourseService.verify_enrollment_code(db=db, enrollment_code=enroll_in.enrollment_code)


@router.get("/{course_id}", response_model=CourseResponse)
def get_course_details(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get course information by ID.
    """
    course = CourseService.get_course_by_id(db=db, course_id=course_id, user=current_user)
    return CourseResponse.model_validate(course)


@router.post("/enroll", response_model=CourseResponse)
def enroll_course(
    enroll_in: CourseEnroll,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["STUDENT"])),
):
    """
    Student enrolls into a course using unique 6-character code.
    """
    return CourseService.enroll_student(db=db, enrollment_code=enroll_in.enrollment_code, user_id=current_user.id)


@router.put("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_in: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Update course details (Course Lecturer or Admin).
    """
    return CourseService.update_course(db=db, course_id=course_id, course_in=course_in, user=current_user)


@router.post("/{course_id}/regenerate-code", response_model=CourseResponse)
def regenerate_enrollment_code(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Regenerate a new 6-character enrollment code for a course (Course Lecturer or Admin).
    """
    return CourseService.regenerate_enrollment_code(db=db, course_id=course_id, user=current_user)


@router.delete("/{course_id}/students/{student_id}")
def remove_enrolled_student(
    course_id: int,
    student_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Remove a student from a course's enrollment list (Course Lecturer or Admin).
    """
    return CourseService.remove_enrolled_student(
        db=db,
        course_id=course_id,
        student_id=student_id,
        user=current_user,
    )


@router.get("/{course_id}/students")
def get_course_students(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Get all enrolled students in a course (Course Lecturer or Admin only).
    """
    return CourseService.get_enrolled_students(db=db, course_id=course_id, user=current_user)


@router.get("/{course_id}/analytics")
def get_course_analytics(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get course learning analytics (class-wide for Lecturer/Admin, personal progress for Student).
    """
    return AnalyticsService.get_course_analytics(db=db, course_id=course_id, user=current_user)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    Delete a course, all its documents, and associated vector chunks.
    """
    CourseService.delete_course(db=db, course_id=course_id, user=current_user)
    return None
