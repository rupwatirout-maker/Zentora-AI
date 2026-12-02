"""Authenticated API endpoints for chat history."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, verify_resource_owner
from app.database.database import get_db
from app.models.user import User
from app.services.chat_service import ChatService


# Mount history routes under /api/history
router = APIRouter(
    prefix="/api/history",
    tags=["History"],
)


# Return chat history only for the authenticated user
@router.get("/{user_id}")
def get_history(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user access on history reads
    verify_resource_owner(
        user_id,
        current_user,
        "You can only access your own chat history.",
    )

    return ChatService.get_chat_history(
        db=db,
        user_id=current_user.id,
    )


# Delete a single chat history record owned by the authenticated user
@router.delete("/{chat_id}")
def delete_history(
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership during deletion
    deleted = ChatService.delete_chat(
        db=db,
        chat_id=chat_id,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found.",
        )

    return {"message": "History deleted successfully."}


# Clear all chat history records owned by the authenticated user
@router.delete("/user/{user_id}")
def clear_history(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user access before bulk deletion
    verify_resource_owner(
        user_id,
        current_user,
        "You can only clear your own chat history.",
    )

    deleted = ChatService.clear_chat_history(
        db=db,
        user_id=current_user.id,
    )

    return {"deleted_records": deleted}
