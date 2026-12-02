"""Authenticated user profile endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, verify_resource_owner
from app.database.database import get_db
from app.models.profile import Profile
from app.models.user import User
from app.schemas.profile_schema import ProfileResponse, ProfileUpdate
from app.services.profile_service import ProfileService


# Mount profile routes under /api/profile
router = APIRouter(
    prefix="/api/profile",
    tags=["Profile"],
)


# Return profile data for the authenticated user
@router.get("/{user_id}", response_model=ProfileResponse)
def get_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership on profile read
    verify_resource_owner(
        user_id,
        current_user,
        "You can only access your own profile.",
    )

    profile = ProfileService.get_profile(
        db=db,
        user_id=current_user.id,
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    return profile


# Update profile data for the authenticated user
@router.put("/{user_id}", response_model=ProfileResponse)
def update_profile(
    user_id: int,
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership on profile update
    verify_resource_owner(
        user_id,
        current_user,
        "You can only update your own profile.",
    )

    profile = (
        db.query(Profile)
        .filter(Profile.user_id == current_user.id)
        .first()
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    return ProfileService.update_profile(
        db=db,
        profile=profile,
        data=data,
    )
