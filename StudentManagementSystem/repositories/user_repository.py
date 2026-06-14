"""
User repository.

Phase 36: Database access for application users (authentication lookup).
Phase 37: Uses shared repository connection helper.
Phase 54: Password hash updates for bcrypt migration.
"""

from models.user import User
from repositories.base_repository import run_query


class UserRepository:
    """Loads and verifies user records from SQLite."""

    def find_all(self):
        """Return all application users ordered by id."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, username, password FROM users ORDER BY id ASC"
            )
            return [
                User(
                    id=row["id"],
                    username=row["username"],
                    password=row["password"],
                )
                for row in cursor.fetchall()
            ]

        return run_query(operation, "Unable to load user records.")

    def find_by_username(self, username):
        """
        Find a user by username.

        Returns:
            User instance or None if not found.
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, username, password FROM users WHERE username = ?",
                (username,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return User(
                id=row["id"],
                username=row["username"],
                password=row["password"],
            )

        return run_query(operation, "Unable to load user record.")

    def find_by_id(self, user_id):
        """Find a user by primary key."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, username, password FROM users WHERE id = ?",
                (user_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return User(
                id=row["id"],
                username=row["username"],
                password=row["password"],
            )

        return run_query(operation, "Unable to load user record.")

    def update_password(self, user_id, hashed_password):
        """Persist a bcrypt password hash for a user."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (hashed_password, user_id),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to update the user password.")
