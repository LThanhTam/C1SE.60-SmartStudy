from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.auth import Token, TokenRefresh, LoginRequest, ChangePasswordRequest, ChangePasswordResponse
from app.schemas.user import UserCreate, UserProfileUpdate, UserResponse, StudentRegisterRequest
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.core.rbac import get_current_active_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user (Student or Lecturer).
    """
    return AuthService.register_user(db=db, user_in=user_in)


@router.post("/register-student", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_student(reg_in: StudentRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a student requiring verified Duy Tan University Student ID (MSSV).
    """
    return AuthService.register_student(db=db, reg_in=reg_in)


@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate user, return JWT access token and refresh token.
    """
    return AuthService.authenticate_user(db=db, login_data=login_data)


@router.post("/refresh", response_model=Token)
def refresh_token(token_data: TokenRefresh, db: Session = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.
    """
    return AuthService.refresh_access_token(db=db, refresh_token=token_data.refresh_token)


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_active_user)):
    """
    Get current logged-in user profile.
    """
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
def update_current_user_alias(
    profile_in: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Alias endpoint for updating current logged-in user's whitelisted profile fields.
    """
    return UserService.update_current_user_profile(
        db=db,
        current_user=current_user,
        profile_in=profile_in,
    )


@router.post("/change-password", response_model=ChangePasswordResponse)
def change_password(
    req: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    Change current authenticated user's password after verifying current password.
    """
    return AuthService.change_password(db=db, current_user=current_user, req=req)
