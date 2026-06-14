"""
Audit trail service layer.

Phase 44: Records field-level changes with user, action, old/new values, and timestamp.
Persisted in the audit_logs table for compliance and change tracking.
"""

from models.audit_log import (
    ACTION_STUDENT_CREATED,
    ACTION_STUDENT_DELETED,
    ACTION_STUDENT_RESTORED,
    ACTION_STUDENT_UPDATED,
    STUDENT_FIELD_LABELS,
    AuditLog,
)
from services.auth_session import get_current_user


class AuditService:
    """Business logic for writing and reading audit trail entries."""

    DEFAULT_LIMIT = 500

    def __init__(self, audit_log_repository):
        self._audit_log_repository = audit_log_repository

    @staticmethod
    def _resolve_username(username=None):
        if username:
            return username
        current_user = get_current_user()
        if current_user is not None:
            return current_user.username
        return "system"

    @staticmethod
    def _normalize_value(value):
        if value is None:
            return ""
        return str(value).strip()

    def record_change(
        self,
        action,
        field_name="",
        old_value="",
        new_value="",
        entity_type="",
        entity_id="",
        username=None,
    ):
        """
        Persist one audit log entry.

        Example:
            record_change(
                ACTION_STUDENT_UPDATED,
                field_name="Name",
                old_value="Lokesh",
                new_value="Lokesh Sharma",
                entity_type="student",
                entity_id="STU001",
            )
        """
        entry = AuditLog(
            username=self._resolve_username(username),
            action=action,
            field_name=field_name,
            old_value=self._normalize_value(old_value),
            new_value=self._normalize_value(new_value),
            entity_type=entity_type,
            entity_id=entity_id,
        )
        return self._audit_log_repository.insert(entry)

    def _log_student_field_changes(
        self,
        action,
        before_values,
        after_values,
        entity_id,
    ):
        entries = []
        for field_name, label in STUDENT_FIELD_LABELS.items():
            old_value = self._normalize_value(before_values.get(field_name, ""))
            new_value = self._normalize_value(after_values.get(field_name, ""))
            if old_value == new_value:
                continue
            entries.append(
                self.record_change(
                    action=action,
                    field_name=label,
                    old_value=old_value,
                    new_value=new_value,
                    entity_type="student",
                    entity_id=entity_id,
                )
            )
        return entries

    def log_student_created(self, student):
        """Log each field on a newly created student."""
        values = student.to_dict()
        return self._log_student_field_changes(
            ACTION_STUDENT_CREATED,
            before_values={field: "" for field in STUDENT_FIELD_LABELS},
            after_values=values,
            entity_id=student.student_id,
        )

    def log_student_updated(self, before_student, after_student):
        """
        Log field-level changes on update.

        Example entry:
            Name: Lokesh → Lokesh Sharma
        """
        return self._log_student_field_changes(
            ACTION_STUDENT_UPDATED,
            before_values=before_student.to_dict(),
            after_values=after_student.to_dict(),
            entity_id=before_student.student_id,
        )

    def log_student_deleted(self, student):
        """Log each removed field when a student is soft-deleted."""
        values = student.to_dict()
        return self._log_student_field_changes(
            ACTION_STUDENT_DELETED,
            before_values=values,
            after_values={field: "" for field in STUDENT_FIELD_LABELS},
            entity_id=student.student_id,
        )

    def log_student_restored(self, student):
        """Log restoration of a soft-deleted student."""
        return self.record_change(
            action=ACTION_STUDENT_RESTORED,
            field_name="Status",
            old_value="Deleted",
            new_value="Active",
            entity_type="student",
            entity_id=student.student_id,
        )

    def get_audit_logs(self, limit=None):
        """Return audit logs newest first."""
        return self._audit_log_repository.find_all(
            limit=limit or self.DEFAULT_LIMIT
        )

    def get_audit_logs_for_entity(self, entity_type, entity_id, limit=100):
        """Return audit history for one entity."""
        return self._audit_log_repository.find_by_entity(
            entity_type,
            entity_id,
            limit=limit,
        )


def record_change(
    action,
    field_name="",
    old_value="",
    new_value="",
    entity_type="",
    entity_id="",
    username=None,
):
    from services.container import get_container

    return get_container().audit_service.record_change(
        action=action,
        field_name=field_name,
        old_value=old_value,
        new_value=new_value,
        entity_type=entity_type,
        entity_id=entity_id,
        username=username,
    )


def get_audit_logs(limit=None):
    from services.container import get_container

    return get_container().audit_service.get_audit_logs(limit=limit)


def get_audit_logs_for_entity(entity_type, entity_id, limit=100):
    from services.container import get_container

    return get_container().audit_service.get_audit_logs_for_entity(
        entity_type,
        entity_id,
        limit=limit,
    )
