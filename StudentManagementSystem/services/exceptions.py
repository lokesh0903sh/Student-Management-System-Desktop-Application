"""
Backward-compatible re-exports for the exceptions package.

Phase 41: Prefer `from exceptions import ...` in new code.
"""

from exceptions import (
    AppError,
    AuthenticationError,
    AccountLockedError,
    SessionExpiredError,
    BackupRestoreError,
    DatabaseError,
    DuplicateStudentError,
    PermissionDeniedError,
    ReportExportError,
    SettingsError,
    StudentNotFoundError,
    ValidationError,
)

__all__ = [
    "AppError",
    "AuthenticationError",
    "AccountLockedError",
    "SessionExpiredError",
    "ValidationError",
    "SettingsError",
    "StudentNotFoundError",
    "DuplicateStudentError",
    "DatabaseError",
    "PermissionDeniedError",
    "ReportExportError",
    "BackupRestoreError",
]
