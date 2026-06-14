"""
Application user entity.

Phase 36: Represents a login account with optional loaded roles for RBAC.
"""


class User:
    """Represents an authenticated application user."""

    def __init__(self, username, password="", id=None, roles=None):
        self.id = id
        self.username = username
        self.password = password
        self.roles = roles or []

    def __repr__(self):
        return f"User(id={self.id!r}, username={self.username!r})"

    def role_names(self):
        """Return a list of role names assigned to this user."""
        return [role.name for role in self.roles]

    def primary_role_name(self):
        """Return the first assigned role name for display purposes."""
        if not self.roles:
            return "Unknown"
        return self.roles[0].name

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "roles": [role.to_dict() for role in self.roles],
        }

    @classmethod
    def from_dict(cls, data):
        from models.role import Role

        roles = [Role.from_dict(item) for item in data.get("roles", [])]
        return cls(
            id=data.get("id"),
            username=data.get("username", ""),
            password=data.get("password", ""),
            roles=roles,
        )
