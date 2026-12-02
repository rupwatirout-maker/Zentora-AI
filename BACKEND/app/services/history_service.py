"""Business logic for user-scoped chat history."""

from sqlalchemy.orm import Session

from app.models.history import History
from app.repositories.history_repository import HistoryRepository


class HistoryService:
    """Handles chat history operations with per-user isolation."""

    # Create a history entry bound to a specific user
    @staticmethod
    def create_history(
        db: Session,
        user_id: int,
        user_message: str,
        assistant_response: str,
    ) -> History:
        history = History(
            user_id=user_id,
            user_message=user_message,
            ai_response=assistant_response,
        )

        return HistoryRepository.create(
            db=db,
            history=history,
        )

    # Return all history entries owned by the requesting user
    @staticmethod
    def get_history(
        db: Session,
        user_id: int,
    ):
        return HistoryRepository.get_all_by_user(
            db=db,
            user_id=user_id,
        )

    # Delete a history entry only if it belongs to the requesting user
    @staticmethod
    def delete_history(
        db: Session,
        history_id: int,
        user_id: int,
    ) -> bool:
        history = HistoryRepository.get_by_id(
            db=db,
            history_id=history_id,
        )

        # Prevent deleting missing records or another user's history
        if history is None or history.user_id != user_id:
            return False

        HistoryRepository.delete(
            db=db,
            history=history,
        )
        return True

    # Remove all history entries belonging to the requesting user
    @staticmethod
    def clear_history(
        db: Session,
        user_id: int,
    ) -> int:
        return HistoryRepository.delete_all_by_user(
            db=db,
            user_id=user_id,
        )
