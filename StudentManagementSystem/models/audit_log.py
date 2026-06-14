"""
Audit log entity model.

Phase 44: Persistent record of who changed what, when, and the before/after values.
"""

from datetime import datetime

ACTION_STUDENT_CREATED = "STUDENT_CREATED"
ACTION_STUDENT_UPDATED = "STUDENT_UPDATED"
ACTION_STUDENT_DELETED = "STUDENT_DELETED"
ACTION_STUDENT_RESTORED = "STUDENT_RESTORED"

STUDENT_FIELD_LABELS = {
    "student_id": "Student ID",
    "name": "Name",
    "email": "Email",
    "phone": "Phone",
    "course": "Course",
}


class AuditLog:
    """Represents one immutable audit trail entry."""

    def __init__(
        self,
        username,
        action,
        old_value="",
        new_value="",
        field_name="",
        entity_type="",
        entity_id="",
        timestamp=None,
        id=None,
    ):
        self.id = id
        self.username = username
        self.action = action
        self.field_name = field_name
        self.old_value = old_value
        self.new_value = new_value
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self):
        return (
            f"AuditLog(id={self.id!r}, user={self.username!r}, action={self.action!r}, "
            f"field={self.field_name!r}, old={self.old_value!r}, new={self.new_value!r})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "action": self.action,
            "field_name": self.field_name,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            username=data.get("username", ""),
            action=data.get("action", ""),
            field_name=data.get("field_name", ""),
            old_value=data.get("old_value", ""),
            new_value=data.get("new_value", ""),
            entity_type=data.get("entity_type", ""),
            entity_id=data.get("entity_id", ""),
            timestamp=data.get("timestamp"),
        )

    def change_summary(self):
        """Human-readable old → new summary for UI display."""
        if self.field_name:
            return f"{self.field_name}: {self.old_value or '-'} → {self.new_value or '-'}"
        if self.old_value or self.new_value:
            return f"{self.old_value or '-'} → {self.new_value or '-'}"
        return self.action
