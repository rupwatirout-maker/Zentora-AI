"""Compatibility wrapper exporting shared authentication dependencies."""

from app.core.dependencies import (
    get_current_user,
    require_admin,
    verify_resource_owner,
)

# Re-export unified authentication dependencies
__all__ = [
    "get_current_user",
    "require_admin",
    "verify_resource_owner",
]
