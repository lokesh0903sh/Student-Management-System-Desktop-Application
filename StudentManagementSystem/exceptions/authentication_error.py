"""
Authentication and session security exceptions.

Phase 54: Login, lockout, and session timeout failures.
"""

from exceptions.base import AppError


class AuthenticationError(AppError):
    """Raised when credentials are invalid or authentication fails."""

    def __init__(self, message="Invalid username or password."):
        super().__init__(message)


class AccountLockedError(AppError):
    """Raised when too many failed login attempts lock an account temporarily."""

    def __init__(self, username, locked_until=None, message=None):
        self.username = username
        self.locked_until = locked_until

        if message is None:
            if locked_until is not None:
                message = (
                    f"Account '{username}' is temporarily locked due to too many "
                    f"failed login attempts. Try again after {locked_until}."
                )
            else:
                message = (
                    f"Account '{username}' is temporarily locked due to too many "
                    "failed login attempts."
                )

        super().__init__(message)


class SessionExpiredError(AppError):
    """Raised when the authenticated session has timed out."""

    def __init__(
        self,
        message="Your session has expired. Please log in again.",
    ):
        super().__init__(message)
