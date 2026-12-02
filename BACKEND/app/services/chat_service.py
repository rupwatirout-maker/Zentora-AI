"""Business logic for user-scoped chat conversations."""

from sqlalchemy.orm import Session

from app.ai.agents.agent_manager import AgentManager
from app.models.chat import Chat
from app.repositories.chat_repository import ChatRepository


class ChatService:
    """Manages chat persistence and per-user isolation."""

    # Generate an assistant reply and store the exchange under the owning user
    @staticmethod
    def send_message(
        db: Session,
        user_id: int,
        message: str,
    ) -> Chat:
        # Generate reply using the active language engine
        response_text = AgentManager.generate_response(
            user_id=user_id,
            message=message,
        )

        # Save message pair scoped to the authenticated user
        chat = Chat(
            user_id=user_id,
            user_message=message,
            ai_response=response_text,
        )

        return ChatRepository.create(
            db=db,
            chat=chat,
        )

    # Fetch a single chat only if it belongs to the requesting user
    @staticmethod
    def get_chat(
        db: Session,
        chat_id: int,
        user_id: int,
    ) -> Chat | None:
        chat = ChatRepository.get_by_id(
            db=db,
            chat_id=chat_id,
        )
        if chat is None or chat.user_id != user_id:
            return None
        return chat

    # Return all chat records belonging to the requesting user
    @staticmethod
    def get_chat_history(
        db: Session,
        user_id: int,
    ):
        return ChatRepository.get_all_by_user(
            db=db,
            user_id=user_id,
        )

    # Delete a chat record only after verifying user ownership
    @staticmethod
    def delete_chat(
        db: Session,
        chat_id: int,
        user_id: int,
    ) -> bool:
        chat = ChatRepository.get_by_id(
            db=db,
            chat_id=chat_id,
        )

        # Reject missing records or records owned by another user
        if chat is None or chat.user_id != user_id:
            return False

        ChatRepository.delete(
            db=db,
            chat=chat,
        )
        return True

    # Delete every chat record owned by the requesting user
    @staticmethod
    def clear_chat_history(
        db: Session,
        user_id: int,
    ) -> int:
        return ChatRepository.delete_all_by_user(
            db=db,
            user_id=user_id,
        )
