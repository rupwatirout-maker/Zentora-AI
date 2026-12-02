"""Authentication request and response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


# Validate registration payload
class UserSignup(BaseModel):
    """Schema for user registration."""

    username: str = Field(
        min_length=3,
        max_length=100,
        validation_alias=AliasChoices("username", "full_name"),
    )
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    # Strip whitespace and reject blank usernames
    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Username cannot be empty.")
        return cleaned

    # Normalize email addresses to lowercase
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    # Enforce bcrypt byte limit on UTF-8 passwords
    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
        return value


# Validate login payload
class UserLogin(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    # Normalize login email to lowercase
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


# Represent bearer access token response
class Token(BaseModel):
    """Schema for authentication token."""

    access_token: str
    token_type: str = "bearer"


# Represent safe public user details
class UserResponse(BaseModel):
    """Schema for user details."""

    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Validate password change payload
class ChangePassword(BaseModel):
    """Schema for password update."""

    old_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)

    # Enforce bcrypt byte limit on new password
    @field_validator("new_password")
    @classmethod
    def validate_new_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
        return value


# Validate password reset request
class ForgotPassword(BaseModel):
    """Schema for password reset request."""

    email: EmailStr


# Validate password reset token and new password
class ResetPassword(BaseModel):
    """Schema for password reset."""

    token: str
    new_password: str = Field(min_length=8, max_length=72)


# Validate partial user profile updates
class UpdateUser(BaseModel):
    """Schema for updating user information."""

    username: Optional[str] = None
    email: Optional[EmailStr] = None

    model_config = ConfigDict(from_attributes=True)
