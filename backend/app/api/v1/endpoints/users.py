from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.rbac import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserProfileUpdate, UserResponse
from app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def read_current_user_profile(current_user: User = Depends(get_current_active_user)):
    """
    Get the currently authenticated user's profile (excludes hashed_password).
    """
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
def update_current_user_profile(
    profile_in: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Update whitelisted personal profile fields for the currently authenticated user.
    Email is read-only and sensitive fields (role, is_active, id, hashed_password) are ignored.
    """
    return UserService.update_current_user_profile(
        db=db,
        current_user=current_user,
        profile_in=profile_in,
    )
