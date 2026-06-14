"""
Notification entity model.

Phase 22: Represents one pending user notification in the FIFO queue.
"""

from datetime import datetime

TYPE_STUDENT_ADDED = "STUDENT_ADDED"
TYPE_STUDENT_DELETED = "STUDENT_DELETED"
TYPE_ATTENDANCE_UPDATED = "ATTENDANCE_UPDATED"
TYPE_MARKS_UPDATED = "MARKS_UPDATED"


class Notification:
    """Represents a single notification message."""

    def __init__(self, notification_type, message, title="", timestamp=None):
        self.notification_type = notification_type
        self.title = title or notification_type.replace("_", " ").title()
        self.message = message
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self):
        return (
            f"Notification(type={self.notification_type!r}, "
            f"title={self.title!r}, message={self.message!r})"
        )

    def to_dict(self):
        return {
            "notification_type": self.notification_type,
            "title": self.title,
            "message": self.message,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            notification_type=data.get("notification_type", ""),
            title=data.get("title", ""),
            message=data.get("message", ""),
            timestamp=data.get("timestamp"),
        )
