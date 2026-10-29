from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from app.schemas.role import RoleResponse


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    role_name: Optional[str] = "STUDENT"


class StudentRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    mssv: str = Field(..., min_length=10, max_length=12, description="Mã số sinh viên trường Đại học Duy Tân")
    phone: Optional[str] = Field(None, max_length=15)
    student_class: Optional[str] = Field(None, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    enrollment_code: Optional[str] = Field(None, max_length=15)


class UserUpdateRole(BaseModel):
    role_name: str


class UserUpdateStatus(BaseModel):
    is_active: bool


class UserResponse(UserBase):
    id: str
    role_id: int
    is_active: bool
    created_at: datetime
    role: Optional[RoleResponse] = None

    model_config = ConfigDict(from_attributes=True)
