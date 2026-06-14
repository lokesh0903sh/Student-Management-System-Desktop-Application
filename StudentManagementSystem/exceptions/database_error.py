"""
Database-related exceptions.

Phase 41: Persistence and SQLite operation failures.
"""

from exceptions.base import AppError


class DatabaseError(AppError):
    """Raised when a SQLite operation fails unexpectedly."""

    def __init__(self, message="Unable to complete the database operation."):
        super().__init__(message)
