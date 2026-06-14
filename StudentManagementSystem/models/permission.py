"""
Permission entity model.

Phase 36: Represents a granular access permission (attendance, marks, etc.).
"""


class Permission:
    """Represents a single permission that can be granted to roles."""

    def __init__(self, name, code, id=None):
        self.id = id
        self.name = name
        self.code = code

    def __repr__(self):
        return (
            f"Permission(id={self.id!r}, name={self.name!r}, code={self.code!r})"
        )

    def __eq__(self, other):
        if not isinstance(other, Permission):
            return NotImplemented
        return (
            self.id == other.id
            and self.name == other.name
            and self.code == other.code
        )

    def to_dict(self):
        return {"id": self.id, "name": self.name, "code": self.code}

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            code=data.get("code", ""),
        )
