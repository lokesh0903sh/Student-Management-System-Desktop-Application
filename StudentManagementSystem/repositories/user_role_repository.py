"""
UserRole repository.

Phase 36: Database access for user-to-role assignments.
Phase 37: Uses shared repository connection helper.
"""

from models.role import Role
from models.user_role import UserRole
from repositories.base_repository import run_query


class UserRoleRepository:
    """Loads user role mappings from SQLite."""

    def get_roles_for_user(self, user_id):
        """
        Return Role instances assigned to the given user.

        Args:
            user_id: Primary key of the users table.

        Returns:
            list[Role]
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT r.id, r.name
                FROM user_roles ur
                JOIN roles r ON r.id = ur.role_id
                WHERE ur.user_id = ?
                ORDER BY r.name
                """,
                (user_id,),
            )
            return [Role(id=row["id"], name=row["name"]) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load user roles.")

    def get_mappings_for_user(self, user_id):
        """Return UserRole mapping rows for a user."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT ur.id, ur.user_id, ur.role_id, u.username, r.name AS role_name
                FROM user_roles ur
                JOIN users u ON u.id = ur.user_id
                JOIN roles r ON r.id = ur.role_id
                WHERE ur.user_id = ?
                ORDER BY r.name
                """,
                (user_id,),
            )
            return [
                UserRole(
                    id=row["id"],
                    user_id=row["user_id"],
                    role_id=row["role_id"],
                    username=row["username"],
                    role_name=row["role_name"],
                )
                for row in cursor.fetchall()
            ]

        return run_query(operation, "Unable to load user role mappings.")
