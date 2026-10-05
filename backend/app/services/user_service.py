from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserResponse


class UserService:
    @staticmethod
    def get_users(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        role_name: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[UserResponse]:
        query = db.query(User)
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
    def update_user_role(db: Session, user_id: str, new_role_name: str) -> UserResponse:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        role = db.query(Role).filter(Role.name == new_role_name.upper()).first()
        if not role:
            role = Role(name=new_role_name.upper(), description=f"{new_role_name} role")
            db.add(role)
            db.commit()
            db.refresh(role)

        user.role_id = role.id
        db.commit()
        db.refresh(user)
        return UserResponse.model_validate(user)

    @staticmethod
    def update_user_status(db: Session, user_id: str, is_active: bool) -> UserResponse:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        user.is_active = is_active
        db.commit()
        db.refresh(user)
        return UserResponse.model_validate(user)
