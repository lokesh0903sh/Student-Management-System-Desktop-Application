"""
Permission repository.

Phase 36: Database access for permission definitions.
Phase 37: Uses shared repository connection helper.
"""

from models.permission import Permission
from repositories.base_repository import run_query


class PermissionRepository:
    """Loads permission records from SQLite."""

    def find_by_code(self, code):
        """Return a Permission by code or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, name, code FROM permissions WHERE code = ?",
                (code,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return Permission(id=row["id"], name=row["name"], code=row["code"])

        return run_query(operation, "Unable to load permission record.")

    def find_all(self):
        """Return all permissions ordered by name."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute("SELECT id, name, code FROM permissions ORDER BY name")
            return [
                Permission(id=row["id"], name=row["name"], code=row["code"])
                for row in cursor.fetchall()
            ]

        return run_query(operation, "Unable to load permission records.")
