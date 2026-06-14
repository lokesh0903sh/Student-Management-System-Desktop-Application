"""
UI error handling helpers.

Phase 13: Centralized QMessageBox display for validation and database errors.
Phase 41: Centralized handling for the custom exception hierarchy.
"""

import sqlite3

from PySide2.QtWidgets import QMessageBox

from exceptions import (
    AppError,
    DatabaseError,
    DuplicateStudentError,
    PermissionDeniedError,
    StudentNotFoundError,
    ValidationError,
)
from utils.app_logger import log_error


def show_validation_error(parent, message):
    """Show a non-blocking validation warning for empty or invalid input."""
    QMessageBox.warning(parent, "Validation Error", message)


def show_duplicate_student_error(parent, student_id):
    """Show an error when a student ID already exists in the database."""
    QMessageBox.critical(
        parent,
        "Duplicate Student ID",
        (
            f"Student ID '{student_id}' already exists.\n\n"
            "Please enter a unique Student ID."
        ),
    )


def show_duplicate_email_error(parent, email):
    """Show an error when an email address already exists in the database."""
    QMessageBox.critical(
        parent,
        "Duplicate Email Address",
        (
            f"Email address '{email}' is already registered to another student.\n\n"
            "Please enter a unique email address."
        ),
    )


def show_database_error(parent, message=None):
    """Show a critical error for unexpected database failures."""
    text = message or "An unexpected database error occurred. Please try again."
    QMessageBox.critical(parent, "Database Error", text)


def show_operation_failed(parent, title, message):
    """Show a critical error when a requested operation could not be completed."""
    log_error(f"{title}: {message}")
    QMessageBox.critical(parent, title, message)


def handle_duplicate_student_error(parent, error):
    """Convert DuplicateStudentError into the appropriate UI dialog."""
    if error.field == "email":
        show_duplicate_email_error(parent, error.value)
    else:
        show_duplicate_student_error(parent, error.value)
    return True


def handle_app_exception(parent, error):
    """
    Convert application exceptions into user-friendly dialogs.

    Returns True if the error was handled, False otherwise.
    """
    if isinstance(error, DuplicateStudentError):
        handle_duplicate_student_error(parent, error)
        return True

    if isinstance(error, StudentNotFoundError):
        show_operation_failed(
            parent,
            "Student Not Found",
            error.message,
        )
        return True

    if isinstance(error, ValidationError):
        show_validation_error(parent, error.message)
        return True

    if isinstance(error, PermissionDeniedError):
        QMessageBox.warning(parent, "Access Denied", error.message)
        return True

    if isinstance(error, DatabaseError):
        log_error(f"Database error: {error.message}", exc_info=error)
        show_database_error(parent, error.message)
        return True

    if isinstance(error, AppError):
        log_error(f"Application error: {error.message}", exc_info=error)
        show_operation_failed(parent, "Operation Failed", error.message)
        return True

    if isinstance(error, sqlite3.Error):
        log_error("Unexpected SQLite error", exc_info=error)
        show_database_error(parent)
        return True

    return False


def handle_database_exception(parent, error):
    """
    Convert service/database exceptions into a user-friendly dialog.

    Returns True if the error was handled, False otherwise.
    """
    return handle_app_exception(parent, error)
