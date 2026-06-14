"""
Notification service layer.

Phase 22: Reusable FIFO notification processing using collections.deque.
UI and business actions enqueue notifications; viewers/process handlers consume them.
"""

from collections import deque

from models.notification import (
    TYPE_ATTENDANCE_UPDATED,
    TYPE_MARKS_UPDATED,
    TYPE_STUDENT_ADDED,
    TYPE_STUDENT_DELETED,
    Notification,
)


class NotificationService:
    """Reusable notification queue with FIFO processing."""

    def __init__(self, max_size=200):
        self._queue = deque(maxlen=max_size)

    def enqueue(self, notification_type, message, title=""):
        """
        Add a notification to the back of the FIFO queue.

        Args:
            notification_type: Notification category constant.
            message: Human-readable notification body.
            title: Optional short title for display.

        Returns:
            Created Notification instance.
        """
        notification = Notification(
            notification_type=notification_type,
            message=message,
            title=title,
        )
        self._queue.append(notification)
        return notification

    def process_next(self):
        """
        Process the oldest pending notification using FIFO order.

        Returns:
            Notification instance if available, otherwise None.
        """
        if not self._queue:
            return None
        return self._queue.popleft()

    def get_pending_notifications(self):
        """Return all pending notifications in FIFO order (oldest first)."""
        return list(self._queue)

    def get_queue_size(self):
        """Return the number of pending notifications."""
        return len(self._queue)

    def has_pending_notifications(self):
        """Return True if at least one notification is waiting."""
        return bool(self._queue)

    def notify_student_added(self, student):
        return self.enqueue(
            TYPE_STUDENT_ADDED,
            f"Student '{student.name}' ({student.student_id}) was added.",
            title="Student Added",
        )

    def notify_student_deleted(self, student):
        return self.enqueue(
            TYPE_STUDENT_DELETED,
            f"Student '{student.name}' ({student.student_id}) was deleted.",
            title="Student Deleted",
        )

    def notify_attendance_updated(self, student_id, attendance_date, status):
        return self.enqueue(
            TYPE_ATTENDANCE_UPDATED,
            (
                f"Attendance for '{student_id}' on {attendance_date} "
                f"was updated to {status}."
            ),
            title="Attendance Updated",
        )

    def notify_marks_updated(self, student_id, subject, marks):
        return self.enqueue(
            TYPE_MARKS_UPDATED,
            f"Marks for '{student_id}' in '{subject}' were updated to {marks}.",
            title="Marks Updated",
        )


notification_service = NotificationService()
