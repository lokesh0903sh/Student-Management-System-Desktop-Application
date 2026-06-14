"""
Custom exception framework.

Phase 41: Centralized application exception hierarchy.

Hierarchy:
    AppError
    ├── ValidationError
    │   └── SettingsError
    ├── AuthenticationError
    │   ├── AccountLockedError
    │   └── SessionExpiredError
    ├── StudentNotFoundError
    ├── StudentAlreadyDeletedError
    ├── StudentNotDeletedError
    ├── DuplicateStudentError
    ├── DatabaseError
    ├── PermissionDeniedError
    ├── ReportExportError
    └── BackupRestoreError
"""

from exceptions.authentication_error import (
    AccountLockedError,
    AuthenticationError,
    SessionExpiredError,
)
from exceptions.base import AppError
from exceptions.database_error import DatabaseError
from exceptions.operation_errors import BackupRestoreError, ReportExportError
from exceptions.permission_denied_error import PermissionDeniedError
from exceptions.student_errors import (
    DuplicateStudentError,
    StudentAlreadyDeletedError,
    StudentNotDeletedError,
    StudentNotFoundError,
)
from exceptions.validation_error import SettingsError, ValidationError

__all__ = [
    "AppError",
    "AuthenticationError",
    "AccountLockedError",
    "SessionExpiredError",
    "ValidationError",
    "SettingsError",
    "StudentNotFoundError",
    "StudentAlreadyDeletedError",
    "StudentNotDeletedError",
    "DuplicateStudentError",
    "DatabaseError",
    "PermissionDeniedError",
    "ReportExportError",
    "BackupRestoreError",
]
