"""
Undo service layer.

Phase 21: Stack-based undo for the last deleted student records.
Phase 52: Undo restores soft-deleted rows instead of re-inserting records.
Uses a Python list as a LIFO stack via append() and pop().
"""

from exceptions import DatabaseError, StudentNotFoundError, ValidationError
from services.advanced_search_service import invalidate_search_cache
from services.attendance_service import refresh_student_cache
from services.course_service import refresh_course_students
from services.student_service import restore_student


# LIFO stack: last soft-deleted student database id is restored first
undo_stack = []


def push_deleted_student(student):
    """
    Push a soft-deleted student id onto the undo stack.

    Args:
        student: Student instance before deletion.

    Returns:
        The database id stored on the stack.
    """
    if student.id is None:
        raise ValidationError("Unable to track undo for a student without a database id.")

    undo_stack.append(student.id)
    return student.id


def undo_last_deleted_student():
    """
    Restore the most recently soft-deleted student using LIFO stack behavior.

    Returns:
        Restored Student instance from the database.

    Raises:
        ValidationError: If the undo stack is empty.
        DatabaseError: If restore fails for a database reason.
    """
    if not undo_stack:
        raise ValidationError("No deleted student is available to undo.")

    student_db_id = undo_stack.pop()
    try:
        restored = restore_student(student_db_id)
        refresh_student_cache()
        refresh_course_students()
        invalidate_search_cache()
        return restored
    except (StudentNotFoundError, DatabaseError, ValidationError):
        undo_stack.append(student_db_id)
        raise


def can_undo_delete():
    """Return True if at least one deleted student can be restored."""
    return bool(undo_stack)


def get_undo_stack_size():
    """Return the number of deleted students stored in the undo stack."""
    return len(undo_stack)
