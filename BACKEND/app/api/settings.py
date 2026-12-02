"""Authenticated user settings endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings as app_settings
from app.core.dependencies import get_current_user, verify_resource_owner
from app.database.database import get_db
from app.models.user import User
from app.schemas.settings_schema import SettingsResponse, SettingsUpdate
from app.services.settings_service import SettingsService


# Mount settings routes under /api/settings
router = APIRouter(
    prefix="/api/settings",
    tags=["Settings"],
)


# Return settings for the authenticated user
@router.get("/{user_id}", response_model=SettingsResponse)
def get_user_settings(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Enforce per-user ownership on settings read
    verify_resource_owner(
        user_id,
        current_user,
        "You cannot access another user's settings.",
    )

    user_settings = SettingsService.get_settings(db, current_user.id)
    if user_settings is None:
        user_settings = SettingsService.create_settings(db, current_user.id)

    return user_settings


# Update settings for the authenticated user
@router.put("/{user_id}", response_model=SettingsResponse)
def update_user_settings(
    user_id: int,
    data: SettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Enforce per-user ownership on settings update
    verify_resource_owner(
        user_id,
        current_user,
        "You cannot modify another user's settings.",
    )

    user_settings = SettingsService.get_settings(db, current_user.id)
    if user_settings is None:
        user_settings = SettingsService.create_settings(db, current_user.id)

    return SettingsService.update_settings(db, user_settings, data)


# Delete settings for the authenticated user
@router.delete("/{user_id}")
def delete_user_settings(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Enforce per-user ownership on settings delete
    verify_resource_owner(
        user_id,
        current_user,
        "You cannot delete another user's settings.",
    )

    deleted = SettingsService.delete_settings(db, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Settings not found.",
        )

    return {"message": "Settings deleted successfully."}


# Return non-sensitive public application metadata
@router.get("/")
def get_application_settings():
    return {
        "project": app_settings.APP_NAME,
        "version": "1.0.0",
        "provider": app_settings.AI_PROVIDER,
    }
