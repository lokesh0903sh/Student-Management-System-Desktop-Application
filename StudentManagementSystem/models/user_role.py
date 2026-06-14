"""
UserRole mapping entity.

Phase 36: Links application users to roles (many-to-many via user_roles table).
"""


class UserRole:
    """Maps a user to a role assignment."""

    def __init__(self, user_id, role_id, id=None, username=None, role_name=None):
        self.id = id
        self.user_id = user_id
        self.role_id = role_id
        self.username = username
        self.role_name = role_name

    def __repr__(self):
        return (
            f"UserRole(id={self.id!r}, user_id={self.user_id!r}, "
            f"role_id={self.role_id!r}, role_name={self.role_name!r})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "role_id": self.role_id,
            "username": self.username,
            "role_name": self.role_name,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            user_id=data.get("user_id"),
            role_id=data.get("role_id"),
            username=data.get("username"),
            role_name=data.get("role_name"),
        )
