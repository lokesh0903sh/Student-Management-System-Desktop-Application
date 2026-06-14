"""
Student domain exceptions.

Phase 41: Student lookup and duplicate detection errors.
"""

from exceptions.base import AppError


class StudentNotFoundError(AppError):
    """Raised when a requested student record does not exist."""

    def __init__(
        self,
        student_db_id=None,
        student_id=None,
        message=None,
    ):
        self.student_db_id = student_db_id
        self.student_id = student_id

        if message is None:
            if student_id:
                message = f"Student ID '{student_id}' was not found."
            elif student_db_id is not None:
                message = f"Student with database id '{student_db_id}' was not found."
            else:
                message = "The requested student record was not found."

        super().__init__(message)


class StudentAlreadyDeletedError(AppError):
    """Raised when an operation targets a student that is already soft-deleted."""

    def __init__(self, student_db_id=None, student_id=None, message=None):
        self.student_db_id = student_db_id
        self.student_id = student_id

        if message is None:
            if student_id:
                message = f"Student ID '{student_id}' is already deleted."
            elif student_db_id is not None:
                message = f"Student with database id '{student_db_id}' is already deleted."
            else:
                message = "The selected student is already deleted."

        super().__init__(message)


class StudentNotDeletedError(AppError):
    """Raised when restore is attempted on an active student."""

    def __init__(self, student_db_id=None, student_id=None, message=None):
        self.student_db_id = student_db_id
        self.student_id = student_id

        if message is None:
            if student_id:
                message = f"Student ID '{student_id}' is not deleted."
            elif student_db_id is not None:
                message = (
                    f"Student with database id '{student_db_id}' is not deleted."
                )
            else:
                message = "The selected student is not deleted."

        super().__init__(message)


class DuplicateStudentError(AppError):
    """Raised when a student ID or email duplicates an existing record."""

    def __init__(self, field, value):
        self.field = field
        self.value = value
        if field == "email":
            message = (
                f"Email address '{value}' is already registered to another student."
            )
        else:
            message = f"Student ID '{value}' already exists."
        super().__init__(message)
