"""Authenticated chat API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, verify_resource_owner
from app.database.database import get_db
from app.models.user import User
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.chat_service import ChatService


# Mount chat routes under /api/chat
router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"],
)


# Send a chat message for the authenticated user
@router.post("/", response_model=ChatResponse)
def send_message(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership on message submission
    verify_resource_owner(
        request.user_id,
        current_user,
        "You can only send messages for your own account.",
    )

    # Generate and store chat entry
    chat = ChatService.send_message(
        db=db,
        user_id=current_user.id,
        message=request.message,
    )

    return ChatResponse(
        id=chat.id,
        user_id=chat.user_id,
        user_message=chat.user_message,
        ai_response=chat.ai_response,
        created_at=chat.created_at,
    )


# Retrieve chat history for the authenticated user
@router.get("/history/{user_id}")
def get_history(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user access on chat history reads
    verify_resource_owner(
        user_id,
        current_user,
        "You can only access your own chat history.",
    )

    return ChatService.get_chat_history(
        db=db,
        user_id=current_user.id,
    )


# Delete a single chat message owned by the authenticated user
@router.delete("/{chat_id}")
def delete_chat(
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce ownership inside ChatService.delete_chat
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

    return {"message": "Chat deleted successfully."}
