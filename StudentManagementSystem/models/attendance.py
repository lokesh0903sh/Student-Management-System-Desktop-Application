"""
Attendance entity model.

Phase 16: Represents a single attendance record for a student on a given date.
"""

PRESENT = "Present"
ABSENT = "Absent"
VALID_STATUSES = (PRESENT, ABSENT)


class Attendance:
    """Represents one attendance entry linked to a student and date."""

    def __init__(
        self,
        student_db_id,
        student_id,
        student_name,
        attendance_date,
        status,
        id=None,
    ):
        self.id = id
        self.student_db_id = student_db_id
        self.student_id = student_id
        self.student_name = student_name
        self.attendance_date = attendance_date
        self.status = status

    def __repr__(self):
        return (
            f"Attendance(id={self.id!r}, student_id={self.student_id!r}, "
            f"date={self.attendance_date!r}, status={self.status!r})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "student_db_id": self.student_db_id,
            "student_id": self.student_id,
            "student_name": self.student_name,
            "attendance_date": self.attendance_date,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            student_db_id=data.get("student_db_id"),
            student_id=data.get("student_id", ""),
            student_name=data.get("student_name", ""),
            attendance_date=data.get("attendance_date", ""),
            status=data.get("status", ""),
        )
