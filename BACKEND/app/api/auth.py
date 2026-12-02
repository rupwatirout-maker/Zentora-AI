"""Authentication API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.user import User
from app.schemas.auth_schema import (
    ChangePassword,
    UserLogin,
    UserResponse,
    UserSignup,
)
from app.services.auth_service import AuthService


# Mount authentication routes under /api/auth
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)


# Register a new user account
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(
    user: UserSignup,
    db: Session = Depends(get_db),
):
    # Create user record and return non-sensitive account details
    try:
        new_user = AuthService.signup(db, user)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    return {
        "message": "User created successfully",
        "user_id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
    }


# Authenticate user credentials and return bearer token
@router.post("/login")
def login(
    user: UserLogin,
    db: Session = Depends(get_db),
):
    # Validate email and password and issue access token
    try:
        return AuthService.login(db, user)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        )


# Return the currently authenticated user profile
@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


# Allow the authenticated user to change their own password
@router.post("/change-password")
def change_password(
    payload: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Validate existing password and persist the new hash
    try:
        AuthService.change_password(
            db=db,
            user=current_user,
            old_password=payload.old_password,
            new_password=payload.new_password,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    return {"message": "Password updated successfully."}
