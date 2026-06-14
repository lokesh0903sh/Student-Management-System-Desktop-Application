"""
Student entity model.

Phase 5: Represents a student record in the application layer.
Phase 52: Soft-delete flags (is_deleted, deleted_at) for data retention.
No database operations — mapping and storage happen in the service layer.
"""


class Student:
    """Represents a student entity with identity and contact details."""

    def __init__(
        self,
        student_id,
        name,
        email="",
        phone="",
        course="",
        id=None,
        is_deleted=False,
        deleted_at=None,
    ):
        self.id = id
        self.student_id = student_id
        self.name = name
        self.email = email
        self.phone = phone
        self.course = course
        self.is_deleted = bool(is_deleted)
        self.deleted_at = deleted_at

    def __repr__(self):
        return (
            f"Student(id={self.id!r}, student_id={self.student_id!r}, "
            f"name={self.name!r}, email={self.email!r}, "
            f"phone={self.phone!r}, course={self.course!r}, "
            f"is_deleted={self.is_deleted!r}, deleted_at={self.deleted_at!r})"
        )

    def __eq__(self, other):
        if not isinstance(other, Student):
            return NotImplemented
        return (
            self.id == other.id
            and self.student_id == other.student_id
            and self.name == other.name
            and self.email == other.email
            and self.phone == other.phone
            and self.course == other.course
            and self.is_deleted == other.is_deleted
            and self.deleted_at == other.deleted_at
        )

    def to_dict(self):
        """Return student data as a plain dictionary."""
        return {
            "id": self.id,
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "course": self.course,
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Student instance from a dictionary."""
        return cls(
            id=data.get("id"),
            student_id=data.get("student_id", ""),
            name=data.get("name", ""),
            email=data.get("email", ""),
            phone=data.get("phone", ""),
            course=data.get("course", ""),
            is_deleted=bool(data.get("is_deleted", 0)),
            deleted_at=data.get("deleted_at"),
        )
