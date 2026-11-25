from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdateRole, UserUpdateStatus
from app.services.user_service import UserService
from app.core.rbac import require_roles

router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    role: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(["ADMIN"])),
):
    """
    Admin endpoint: List all users with pagination, role filter, and keyword search.
    """
    return UserService.get_users(db=db, skip=skip, limit=limit, role_name=role, search=search)


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(["ADMIN"])),
):
    """
    Admin endpoint: Get user details by ID.
    """
    return UserService.get_user_by_id(db=db, user_id=user_id)


@router.put("/users/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: str,
    role_in: UserUpdateRole,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(["ADMIN"])),
):
    """
    Admin endpoint: Change role of a user (STUDENT, LECTURER, ADMIN).
    """
    return UserService.update_user_role(db=db, user_id=user_id, new_role_name=role_in.role_name)


@router.put("/users/{user_id}/status", response_model=UserResponse)
def update_user_status(
    user_id: str,
    status_in: UserUpdateStatus,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(["ADMIN"])),
):
    """
    Admin endpoint: Activate or deactivate a user account.
    """
    return UserService.update_user_status(db=db, user_id=user_id, is_active=status_in.is_active)
