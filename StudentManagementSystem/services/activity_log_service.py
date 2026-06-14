"""
Activity log service layer.

Phase 20: FIFO activity stream using collections.deque.
UI and business actions append events; viewers read the stream via this service.
"""

from collections import deque

from models.activity_log import (
    ACTION_ATTENDANCE_UPDATED,
    ACTION_LOGIN,
    ACTION_LOGOUT,
    ACTION_MARKS_UPDATED,
    ACTION_STUDENT_ADDED,
    ACTION_STUDENT_DELETED,
    ACTION_STUDENT_UPDATED,
    ActivityLog,
)

# FIFO queue for activity stream processing (maxlen prevents unbounded memory use)
activity_queue = deque(maxlen=500)


def log_activity(action, message, username="admin"):
    """
    Append a new activity entry to the back of the queue.

    Args:
        action: Activity action constant.
        message: Human-readable description.
        username: User associated with the action.

    Returns:
        The created ActivityLog instance.
    """
    entry = ActivityLog(action=action, message=message, username=username)
    activity_queue.append(entry)
    return entry


def get_activity_logs():
    """
    Return all activity logs in FIFO order (oldest first).

    Returns:
        List of ActivityLog instances.
    """
    return list(activity_queue)


def get_recent_activity_logs():
    """
    Return activity logs with newest entries first for UI display.

    Returns:
        List of ActivityLog instances in reverse chronological order.
    """
    return list(reversed(activity_queue))


def process_next_activity():
    """
    Process the next activity using FIFO order.

    Removes and returns the oldest activity from the queue.

    Returns:
        ActivityLog instance if available, otherwise None.
    """
    if not activity_queue:
        return None
    return activity_queue.popleft()


def get_activity_queue_size():
    """Return the number of pending activities in the queue."""
    return len(activity_queue)


def log_login(username):
    return log_activity(
        ACTION_LOGIN,
        f"User '{username}' logged in successfully.",
        username=username,
    )


def log_logout(username="admin"):
    return log_activity(
        ACTION_LOGOUT,
        f"User '{username}' logged out.",
        username=username,
    )


def log_student_added(student):
    return log_activity(
        ACTION_STUDENT_ADDED,
        f"Student '{student.name}' ({student.student_id}) was added.",
    )


def log_student_updated(student):
    return log_activity(
        ACTION_STUDENT_UPDATED,
        f"Student '{student.name}' ({student.student_id}) was updated.",
    )


def log_student_deleted(student):
    return log_activity(
        ACTION_STUDENT_DELETED,
        f"Student '{student.name}' ({student.student_id}) was deleted.",
    )


def log_marks_updated(student_id, subject, marks):
    return log_activity(
        ACTION_MARKS_UPDATED,
        f"Marks updated for student '{student_id}' in '{subject}': {marks}.",
    )


def log_attendance_updated(student_id, attendance_date, status):
    return log_activity(
        ACTION_ATTENDANCE_UPDATED,
        (
            f"Attendance updated for student '{student_id}' on "
            f"{attendance_date}: {status}."
        ),
    )
