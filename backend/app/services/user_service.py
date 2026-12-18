import secrets
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_password_hash
from app.models.user import User
from app.models.role import Role, RoleEnum
from app.schemas.user import (
    AdminCreateUserRequest,
    AdminCreateUserResponse,
    UserProfileUpdate,
    UserResponse,
)


class UserService:
    @staticmethod
    def update_current_user_profile(
        db: Session,
        current_user: User,
        profile_in: UserProfileUpdate,
    ) -> UserResponse:
        """
        Update only whitelisted non-sensitive profile fields of the authenticated user.
        Mass assignment protection: role, is_active, id, email, hashed_password are never touched.
        """
        fields_set = profile_in.model_fields_set
        if "full_name" in fields_set:
            if profile_in.full_name is None:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Họ và tên không được để trống.",
                )
            current_user.full_name = profile_in.full_name
        if "student_code" in fields_set:
            current_user.student_code = profile_in.student_code
        if "phone" in fields_set:
            current_user.phone = profile_in.phone
        if "department" in fields_set:
            current_user.department = profile_in.department

        db.commit()
        db.refresh(current_user)
        return UserResponse.model_validate(current_user)
    @staticmethod
    def _resolve_role(db: Session, role_name: Optional[str], default: str = "LECTURER") -> Role:
        normalized = (role_name or default).strip().upper()
        valid_roles = {r.value for r in RoleEnum}
        if normalized not in valid_roles:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vai trò '{role_name}' không hợp lệ. Chỉ chấp nhận: {', '.join(sorted(valid_roles))}.",
            )
        role = db.query(Role).filter(Role.name == normalized).first()
        if not role:
            role = Role(name=normalized, description=f"{normalized} role")
            db.add(role)
            db.commit()
            db.refresh(role)
        return role

    @staticmethod
    def create_user(db: Session, user_in: AdminCreateUserRequest) -> AdminCreateUserResponse:
        clean_email = user_in.email.strip().lower()
        existing = db.query(User).filter(func.lower(User.email) == clean_email).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{clean_email}' đã tồn tại trong hệ thống.",
            )

        role = UserService._resolve_role(db=db, role_name=user_in.role, default="LECTURER")

        generated_password: Optional[str] = None
        raw_password = user_in.password if user_in.password and user_in.password.strip() else None
        if raw_password is None:
            raw_password = f"Ss@{secrets.token_urlsafe(7)}"
            generated_password = raw_password
        elif len(raw_password) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mật khẩu phải có tối thiểu 8 ký tự.",
            )

        new_user = User(
            email=clean_email,
            full_name=user_in.full_name.strip(),
            hashed_password=get_password_hash(raw_password),
            role_id=role.id,
            is_active=user_in.is_active,
        )
        db.add(new_user)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{clean_email}' đã tồn tại trong hệ thống.",
            )
        db.refresh(new_user)

        resp = AdminCreateUserResponse.model_validate(new_user)
        resp.generated_password = generated_password
        return resp

    @staticmethod
    def get_users(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        role_name: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[UserResponse]:
        query = db.query(User).options(joinedload(User.role))
        if role_name:
            query = query.join(Role).filter(Role.name == role_name.upper())
        if search:
            query = query.filter(
                (User.email.ilike(f"%{search}%")) | (User.full_name.ilike(f"%{search}%"))
            )
        users = query.offset(skip).limit(limit).all()
        return [UserResponse.model_validate(u) for u in users]

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> UserResponse:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return UserResponse.model_validate(user)

    @staticmethod
    def update_user_role(
        db: Session,
        user_id: str,
        new_role_name: str,
        acting_admin_id: Optional[str] = None,
    ) -> UserResponse:
        role = UserService._resolve_role(db=db, role_name=new_role_name, default="")

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if acting_admin_id and str(user.id) == str(acting_admin_id) and role.name != RoleEnum.ADMIN.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không thể tự hạ quyền tài khoản Quản trị viên đang đăng nhập.",
            )

        user.role_id = role.id
        db.commit()
        db.refresh(user)
        return UserResponse.model_validate(user)

    @staticmethod
    def update_user_status(
        db: Session,
        user_id: str,
        is_active: bool,
        acting_admin_id: Optional[str] = None,
    ) -> UserResponse:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if acting_admin_id and str(user.id) == str(acting_admin_id) and not is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không thể tự vô hiệu hóa tài khoản Quản trị viên đang đăng nhập.",
            )

        user.is_active = is_active
        db.commit()
        db.refresh(user)
        return UserResponse.model_validate(user)

    @staticmethod
    def reset_user_password(db: Session, user_id: str, new_password: str) -> dict:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        if len(new_password or "") < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mật khẩu mới phải có tối thiểu 8 ký tự.",
            )
        user.hashed_password = get_password_hash(new_password)
        user.token_version = int(user.token_version or 0) + 1
        db.commit()
        return {
            "status": "success",
            "message": f"Đã đặt lại mật khẩu thành công cho {user.email}.",
        }

    @staticmethod
    def delete_user(
        db: Session,
        user_id: str,
        acting_admin_id: Optional[str] = None,
    ) -> dict:
        from app.models.chat import ChatSession
        from app.models.course import Course, CourseEnrollment
        from app.models.document import Document
        from app.models.quiz import Quiz, QuizAttempt

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        if acting_admin_id and str(user.id) == str(acting_admin_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Không thể tự xóa tài khoản Quản trị viên đang đăng nhập.",
            )

        owns_course = db.query(Course.id).filter(Course.creator_id == user.id).first() is not None
        owns_doc = db.query(Document.id).filter(Document.uploader_id == user.id).first() is not None
        owns_quiz = db.query(Quiz.id).filter(Quiz.creator_id == user.id).first() is not None
        if owns_course or owns_doc or owns_quiz:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Không thể xóa người dùng đang sở hữu môn học, tài liệu hoặc đề kiểm tra. Hãy vô hiệu hóa tài khoản thay thế.",
            )

        for att in db.query(QuizAttempt).filter(QuizAttempt.user_id == user.id).all():
            db.delete(att)
        for sess in db.query(ChatSession).filter(ChatSession.user_id == user.id).all():
            db.delete(sess)
        db.query(CourseEnrollment).filter(CourseEnrollment.user_id == user.id).delete()

        deleted_email = user.email
        db.delete(user)
        db.commit()
        return {
            "status": "success",
            "message": f"Đã xóa tài khoản {deleted_email} thành công.",
        }
