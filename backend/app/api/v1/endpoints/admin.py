from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.evaluation import RAGConfigResponse, RAGConfigUpdate
from app.schemas.user import (
    AdminCreateUserRequest,
    AdminCreateUserResponse,
    AdminResetPasswordRequest,
    UserResponse,
    UserUpdateRole,
    UserUpdateStatus,
)
from app.services.rag_config_service import RAGConfigService
from app.services.user_service import UserService
from app.core.rbac import require_role

router = APIRouter()


@router.post("/users", response_model=AdminCreateUserResponse, status_code=status.HTTP_201_CREATED)
def create_user_by_admin(
    user_in: AdminCreateUserRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Create a new Lecturer, Student, or Admin account.
    """
    return UserService.create_user(db=db, user_in=user_in)


@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    role: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: List all users with pagination, role filter, and keyword search.
    """
    return UserService.get_users(db=db, skip=skip, limit=limit, role_name=role, search=search)


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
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
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Change role of a user (STUDENT, LECTURER, ADMIN).
    """
    return UserService.update_user_role(
        db=db,
        user_id=user_id,
        new_role_name=role_in.role_name,
        acting_admin_id=admin.id,
    )


@router.put("/users/{user_id}/status", response_model=UserResponse)
def update_user_status(
    user_id: str,
    status_in: UserUpdateStatus,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Activate or deactivate a user account.
    """
    return UserService.update_user_status(
        db=db,
        user_id=user_id,
        is_active=status_in.is_active,
        acting_admin_id=admin.id,
    )


@router.put("/users/{user_id}/reset-password")
def reset_user_password(
    user_id: str,
    req: AdminResetPasswordRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Reset password for a user account.
    """
    return UserService.reset_user_password(db=db, user_id=user_id, new_password=req.new_password)


@router.delete("/users/{user_id}")
def delete_user_account(
    user_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Delete a non-content-owning user account (e.g., temporary or test accounts).
    """
    return UserService.delete_user(db=db, user_id=user_id, acting_admin_id=admin.id)


@router.get("/rag-config", response_model=RAGConfigResponse)
def get_rag_config(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Retrieve persisted RAG Engine hyperparameters.
    """
    return RAGConfigService.get_config(db)


@router.put("/rag-config", response_model=RAGConfigResponse)
def update_rag_config(
    req: RAGConfigUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    Admin endpoint: Update and persist RAG Engine hyperparameters (cosine_threshold, top_k, chunk_size).
    """
    return RAGConfigService.update_config(db=db, req=req)
