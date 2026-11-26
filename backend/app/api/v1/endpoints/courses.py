from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.course import CourseCreate, CourseResponse, CourseEnroll
from app.services.course_service import CourseService
from app.services.analytics_service import AnalyticsService
from app.core.rbac import get_current_active_user, require_roles

router = APIRouter()


@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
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
def get_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get all courses accessible by current user.
    """
    return CourseService.get_user_courses(db=db, user=current_user)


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
    current_user: User = Depends(get_current_active_user),
):
    """
    Student enrolls into a course using unique 6-character code.
    """
    return CourseService.enroll_student(db=db, enrollment_code=enroll_in.enrollment_code, user_id=current_user.id)


@router.get("/{course_id}/students")
def get_course_students(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Get all enrolled students in a course.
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
