from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.user import UserResponse


class CourseBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    course_code: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    semester: Optional[str] = "Học kỳ 1 - 2026"


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    semester: Optional[str] = None


class CourseEnroll(BaseModel):
    enrollment_code: str = Field(..., min_length=1, max_length=50)


class CourseCodeVerifyResponse(BaseModel):
    valid: bool = True
    enrollment_code: str
    course_code: str
    title: str
    semester: str


class CourseResponse(CourseBase):
    id: int
    enrollment_code: str
    creator_id: str
    created_at: datetime
    creator: Optional[UserResponse] = None
    total_students: Optional[int] = 0
    total_documents: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True)
