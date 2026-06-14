"""
Course entity model.

Phase 18: Represents a course offered by the institution.
"""


class Course:
    """Represents a course with a unique code and display name."""

    def __init__(self, course_code, course_name, description="", id=None):
        self.id = id
        self.course_code = course_code
        self.course_name = course_name
        self.description = description

    def __repr__(self):
        return (
            f"Course(id={self.id!r}, course_code={self.course_code!r}, "
            f"course_name={self.course_name!r})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "course_code": self.course_code,
            "course_name": self.course_name,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            course_code=data.get("course_code", ""),
            course_name=data.get("course_name", ""),
            description=data.get("description", ""),
        )
