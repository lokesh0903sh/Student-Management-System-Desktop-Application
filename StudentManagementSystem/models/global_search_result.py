"""
Global search result model.

Phase 55: Unified search result across students, attendance, marks, and courses.
"""

ENTITY_STUDENT = "Student"
ENTITY_ATTENDANCE = "Attendance"
ENTITY_MARKS = "Marks"
ENTITY_COURSE = "Course"


class GlobalSearchResult:
    """One matching record returned by the global search service."""

    def __init__(
        self,
        entity_type,
        record_id,
        title,
        summary,
        reference="",
        matched_field="",
    ):
        self.entity_type = entity_type
        self.record_id = record_id
        self.title = title
        self.summary = summary
        self.reference = reference
        self.matched_field = matched_field

    def __repr__(self):
        return (
            f"GlobalSearchResult(type={self.entity_type!r}, id={self.record_id!r}, "
            f"title={self.title!r})"
        )

    def to_dict(self):
        return {
            "entity_type": self.entity_type,
            "record_id": self.record_id,
            "title": self.title,
            "summary": self.summary,
            "reference": self.reference,
            "matched_field": self.matched_field,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            entity_type=data.get("entity_type", ""),
            record_id=data.get("record_id"),
            title=data.get("title", ""),
            summary=data.get("summary", ""),
            reference=data.get("reference", ""),
            matched_field=data.get("matched_field", ""),
        )
