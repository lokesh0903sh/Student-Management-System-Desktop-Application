"""
Activity log entity model.

Phase 20: Represents one event in the application activity stream.
"""

from datetime import datetime

ACTION_LOGIN = "LOGIN"
ACTION_LOGOUT = "LOGOUT"
ACTION_STUDENT_ADDED = "STUDENT_ADDED"
ACTION_STUDENT_UPDATED = "STUDENT_UPDATED"
ACTION_STUDENT_DELETED = "STUDENT_DELETED"
ACTION_MARKS_UPDATED = "MARKS_UPDATED"
ACTION_ATTENDANCE_UPDATED = "ATTENDANCE_UPDATED"


class ActivityLog:
    """Represents a single activity log entry."""

    def __init__(self, action, message, username="admin", timestamp=None):
        self.action = action
        self.message = message
        self.username = username
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self):
        return (
            f"ActivityLog(action={self.action!r}, message={self.message!r}, "
            f"timestamp={self.timestamp!r})"
        )

    def to_dict(self):
        return {
            "action": self.action,
            "message": self.message,
            "username": self.username,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            action=data.get("action", ""),
            message=data.get("message", ""),
            username=data.get("username", "admin"),
            timestamp=data.get("timestamp"),
        )
