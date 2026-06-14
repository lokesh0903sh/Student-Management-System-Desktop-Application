"""
Role repository.

Phase 36: Database access for role definitions.
Phase 37: Uses shared repository connection helper.
"""

from models.role import Role
from repositories.base_repository import run_query


class RoleRepository:
    """Loads role records from SQLite."""

    def find_by_id(self, role_id):
        """Return a Role by id or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, name FROM roles WHERE id = ?",
                (role_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return Role(id=row["id"], name=row["name"])

        return run_query(operation, "Unable to load role record.")

    def find_by_name(self, name):
        """Return a Role by name or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, name FROM roles WHERE name = ?",
                (name,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return Role(id=row["id"], name=row["name"])

        return run_query(operation, "Unable to load role record.")

    def find_all(self):
        """Return all roles ordered by name."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute("SELECT id, name FROM roles ORDER BY name")
            return [Role(id=row["id"], name=row["name"]) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load role records.")
