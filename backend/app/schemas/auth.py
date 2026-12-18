from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from app.core.security import validate_password_byte_length
from app.schemas.user import UserResponse


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenRefresh(BaseModel):
    refresh_token: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
    confirm_password: Optional[str] = None

    @field_validator("new_password")
    @classmethod
    def check_new_password_bytes(cls, v: str) -> str:
        return validate_password_byte_length(v)


class ChangePasswordResponse(BaseModel):
    status: str = "success"
    message: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
