"""
Base application exception.

Phase 41: Root of the custom exception hierarchy for centralized handling.
"""


class AppError(Exception):
    """Base class for all application-specific exceptions."""

    def __init__(self, message="An application error occurred."):
        super().__init__(message)
        self.message = message

    def __str__(self):
        return self.message
