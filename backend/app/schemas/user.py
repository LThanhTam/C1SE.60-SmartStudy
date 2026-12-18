import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict, Field, field_validator
from app.core.security import validate_password_byte_length
from app.schemas.role import RoleResponse


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    role_name: Optional[str] = "STUDENT"

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, v: str) -> str:
        return validate_password_byte_length(v)


class StudentRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    mssv: str = Field(..., min_length=10, max_length=12, description="Mã số sinh viên trường Đại học Duy Tân")
    phone: Optional[str] = Field(None, max_length=15)
    student_class: Optional[str] = Field(None, max_length=50)
    password: str = Field(..., min_length=8, max_length=100)
    enrollment_code: Optional[str] = Field(None, max_length=15)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, v: str) -> str:
        return validate_password_byte_length(v)


class UserUpdateRole(BaseModel):
    role_name: str


class UserUpdateStatus(BaseModel):
    is_active: bool


class UserProfileUpdate(BaseModel):
    """Strict whitelisted schema for self-service profile updates (mass-assignment protected)."""

    model_config = ConfigDict(extra="ignore")

    full_name: Optional[str] = None
    student_code: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 2 or len(cleaned) > 100:
            raise ValueError("Họ và tên phải có từ 2 đến 100 ký tự.")
        return cleaned

    @field_validator("student_code")
    @classmethod
    def validate_student_code(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            return None
        if len(cleaned) > 30:
            raise ValueError("Mã sinh viên / Mã cán bộ không được vượt quá 30 ký tự.")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip()
        if not cleaned:
            return None
        if not re.match(r"^[0-9+\-\s()]{7,20}$", cleaned):
            raise ValueError("Số điện thoại không hợp lệ (7–20 ký tự số).")
        return cleaned

    @field_validator("department")
    @classmethod
    def validate_department(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = " ".join(v.strip().split())
        if not cleaned:
            return None
        if len(cleaned) > 120:
            raise ValueError("Khoa / Lớp không được vượt quá 120 ký tự.")
        return cleaned


class UserResponse(UserBase):
    id: str
    role_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    student_code: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    role: Optional[RoleResponse] = None

    model_config = ConfigDict(from_attributes=True)


class AdminCreateUserRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: Optional[str] = Field(None, max_length=100)
    role: str = Field("LECTURER")
    is_active: bool = True

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_password_byte_length(v)


class AdminCreateUserResponse(UserResponse):
    generated_password: Optional[str] = None


class AdminResetPasswordRequest(BaseModel):
    new_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def check_new_password_bytes(cls, v: str) -> str:
        return validate_password_byte_length(v)
