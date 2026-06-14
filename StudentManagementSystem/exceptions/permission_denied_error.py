"""
Authorization exceptions.

Phase 41: Role-based access control failures.
"""

from exceptions.base import AppError


class PermissionDeniedError(AppError):
    """Raised when a user lacks permission for a protected action or screen."""

    def __init__(self, message="You do not have permission to perform this action."):
        super().__init__(message)
