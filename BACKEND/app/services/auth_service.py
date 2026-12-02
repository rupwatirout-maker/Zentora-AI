"""Authentication business logic."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.profile import Profile
from app.models.settings import Settings
from app.models.user import User
from app.schemas.auth_schema import UserLogin, UserSignup


class AuthService:
    """Handles user registration, login, and password updates."""

    # Register a new user with isolated default profile and settings
    @staticmethod
    def signup(db: Session, user_data: UserSignup) -> User:
        normalized_email = str(user_data.email).strip().lower()
        normalized_username = user_data.username.strip()

        # Prevent duplicate emails or usernames
        existing_user = (
            db.query(User)
            .filter(
                (func.lower(User.email) == normalized_email)
                | (func.lower(User.username) == normalized_username.lower())
            )
            .first()
        )
        if existing_user:
            raise ValueError("Email or username already registered.")

        # Create user record with hashed password
        new_user = User(
            username=normalized_username,
            email=normalized_email,
            hashed_password=hash_password(user_data.password),
            role="user",
            is_active=True,
        )

        # Persist user, profile, and settings in one atomic transaction
        try:
            db.add(new_user)
            db.flush()

            db.add(
                Profile(
                    user_id=new_user.id,
                    full_name=normalized_username,
                )
            )
            db.add(Settings(user_id=new_user.id))

            db.commit()
            db.refresh(new_user)
        except Exception:
            db.rollback()
            raise

        return new_user

    # Authenticate credentials and issue a signed JWT access token
    @staticmethod
    def login(db: Session, user_data: UserLogin) -> dict:
        normalized_email = str(user_data.email).strip().lower()

        # Look up account by normalized email
        user = (
            db.query(User)
            .filter(func.lower(User.email) == normalized_email)
            .first()
        )

        # Reject missing or inactive accounts
        if not user or not user.is_active:
            raise ValueError("Invalid credentials.")

        # Verify submitted password against stored hash
        if not verify_password(user_data.password, user.hashed_password):
            raise ValueError("Invalid credentials.")

        # Sign access token containing identity and role claims
        access_token = create_access_token(
            {
                "sub": user.email,
                "user_id": user.id,
                "email": user.email,
                "role": user.role,
            }
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
            },
        }

    # Verify current password and store a new password hash
    @staticmethod
    def change_password(
        db: Session,
        user: User,
        old_password: str,
        new_password: str,
    ) -> None:
        # Confirm existing password matches stored hash
        if not verify_password(old_password, user.hashed_password):
            raise ValueError("Current password is incorrect.")

        # Prevent reusing the same password
        if old_password == new_password:
            raise ValueError("New password must be different from current password.")

        # Update password hash and commit transaction
        try:
            user.hashed_password = hash_password(new_password)
            db.commit()
            db.refresh(user)
        except Exception:
            db.rollback()
            raise
