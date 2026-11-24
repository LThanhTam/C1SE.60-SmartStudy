from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
import jwt

from app.models.user import User
from app.models.role import Role, RoleEnum
from app.schemas.auth import Token, LoginRequest
from app.schemas.user import UserCreate, UserResponse, StudentRegisterRequest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class AuthService:
    @staticmethod
    def register_user(db: Session, user_in: UserCreate) -> UserResponse:
        existing_user = db.query(User).filter(User.email == user_in.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered"
            )

        role_name = (user_in.role_name or "STUDENT").upper()
        if role_name == "ADMIN":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Không được phép tự đăng ký tài khoản Quản trị viên (ADMIN)."
            )
        if role_name not in ("STUDENT", "LECTURER"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vai trò '{role_name}' không hợp lệ."
            )
        role = db.query(Role).filter(Role.name == role_name).first()
        if not role:
            role = Role(name=role_name, description=f"{role_name} role")
            db.add(role)
            db.commit()
            db.refresh(role)

        new_user = User(
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=get_password_hash(user_in.password),
            role_id=role.id,
            is_active=True,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return UserResponse.model_validate(new_user)

    @staticmethod
    def register_student(db: Session, reg_in: StudentRegisterRequest) -> UserResponse:
        clean_mssv = reg_in.mssv.strip()
        # DTU MSSV validation: 10-11 digits, starts with 27-32 (K27 to K32)
        valid_cohorts = ("27", "28", "29", "30", "31", "32")
        if not (clean_mssv.isdigit() and len(clean_mssv) in (10, 11) and clean_mssv.startswith(valid_cohorts)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Mã số sinh viên '{clean_mssv}' không hợp lệ hoặc không thuộc hệ thống Đại học Duy Tân (Phải gồm 10-11 chữ số, thuộc các khóa K27-K32 có đầu từ 27 đến 32, ví dụ: 28211101234)."
            )

        existing_user = db.query(User).filter(User.email == reg_in.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{reg_in.email}' đã được đăng ký tài khoản trong hệ thống."
            )

        role = db.query(Role).filter(Role.name == "STUDENT").first()
        if not role:
            role = Role(name="STUDENT", description="Student role")
            db.add(role)
            db.commit()
            db.refresh(role)

        new_user = User(
            email=reg_in.email,
            full_name=reg_in.full_name,
            hashed_password=get_password_hash(reg_in.password),
            role_id=role.id,
            is_active=True,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Auto-enroll if valid enrollment_code was supplied
        if reg_in.enrollment_code and reg_in.enrollment_code.strip():
            from app.models.course import Course, CourseEnrollment
            course = db.query(Course).filter(
                Course.enrollment_code == reg_in.enrollment_code.strip().upper()
            ).first()
            if course:
                exists = db.query(CourseEnrollment).filter(
                    CourseEnrollment.course_id == course.id,
                    CourseEnrollment.user_id == new_user.id,
                ).first()
                if not exists:
                    db.add(CourseEnrollment(course_id=course.id, user_id=new_user.id))
                    db.commit()

        return UserResponse.model_validate(new_user)

    @staticmethod
    def authenticate_user(db: Session, login_data: LoginRequest) -> Token:
        user = db.query(User).filter(User.email == login_data.email).first()
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive account. Please contact an administrator.",
            )

        role_name = user.role.name if user.role else "STUDENT"
        access_token = create_access_token(subject=user.id, role=role_name)
        refresh_token = create_refresh_token(subject=user.id, role=role_name)

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )

    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> Token:
        try:
            payload = decode_token(refresh_token)
            user_id = payload.get("sub")
            token_type = payload.get("type")
            if not user_id or token_type != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token",
                )
        except jwt.PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Expired or invalid refresh token",
            )

        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        role_name = user.role.name if user.role else "STUDENT"
        new_access_token = create_access_token(subject=user.id, role=role_name)
        new_refresh_token = create_refresh_token(subject=user.id, role=role_name)

        return Token(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
