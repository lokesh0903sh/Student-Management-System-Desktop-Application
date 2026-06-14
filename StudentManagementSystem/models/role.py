class Role:
    """Represents a named role assigned to users."""

    def __init__(self, name, id=None):
        self.id = id
        self.name = name

    def __repr__(self):
        return f"Role(id={self.id!r}, name={self.name!r})"

    def __eq__(self, other):
        if not isinstance(other, Role):
            return NotImplemented
        return self.id == other.id and self.name == other.name

    def to_dict(self):
        return {"id": self.id, "name": self.name}

    @classmethod
    def from_dict(cls, data):
        return cls(id=data.get("id"), name=data.get("name", ""))
