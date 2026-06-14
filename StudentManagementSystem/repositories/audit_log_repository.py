"""
Audit log repository.

Phase 44: SQLite persistence for the audit_logs table.
"""

from models.audit_log import AuditLog
from repositories.base_repository import run_query

_AUDIT_COLUMNS = (
    "id, username, action, field_name, old_value, new_value, "
    "entity_type, entity_id, timestamp"
)


def _row_to_audit_log(row):
    return AuditLog.from_dict(dict(row))


class AuditLogRepository:
    """Persists and loads audit trail entries from SQLite."""

    def insert(self, audit_log):
        """Insert one audit log entry. Returns the saved AuditLog with id."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO audit_logs (
                    username, action, field_name, old_value, new_value,
                    entity_type, entity_id, timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    audit_log.username,
                    audit_log.action,
                    audit_log.field_name,
                    audit_log.old_value,
                    audit_log.new_value,
                    audit_log.entity_type,
                    audit_log.entity_id,
                    audit_log.timestamp,
                ),
            )
            connection.commit()
            audit_log.id = cursor.lastrowid
            return audit_log

        return run_query(operation, "Unable to save the audit log entry.")

    def find_all(self, limit=500):
        """Return audit logs newest first."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_AUDIT_COLUMNS}
                FROM audit_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            )
            return [_row_to_audit_log(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load audit log records.")

    def find_by_entity(self, entity_type, entity_id, limit=100):
        """Return audit logs for a specific entity, newest first."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_AUDIT_COLUMNS}
                FROM audit_logs
                WHERE entity_type = ? AND entity_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (entity_type, entity_id, limit),
            )
            return [_row_to_audit_log(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load audit logs for the entity.")
