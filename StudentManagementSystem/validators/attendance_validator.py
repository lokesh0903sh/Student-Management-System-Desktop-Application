"""
Attendance validator.

Phase 42: Validates attendance input outside the UI layer.
"""

from models.attendance import ABSENT, PRESENT, VALID_STATUSES
from exceptions import ValidationError


class AttendanceValidator:
    """Validates attendance marking input according to business rules."""

    def validate_mark_request(self, student_id, attendance_date, status):
        """
        Validate attendance marking inputs.

        Returns:
            dict with normalized values.

        Raises:
            ValidationError: If any value is invalid.
        """
        normalized_id = (student_id or "").strip()
        normalized_date = (attendance_date or "").strip()
        normalized_status = (status or "").strip()

        if not normalized_id:
            raise ValidationError(
                "Please enter a Student ID to mark attendance.",
                field="student_id",
            )

        if not normalized_date:
            raise ValidationError(
                "Attendance date is required.",
                field="attendance_date",
            )

        self.validate_status(normalized_status)

        return {
            "student_id": normalized_id,
            "attendance_date": normalized_date,
            "status": normalized_status,
        }

    @staticmethod
    def validate_status(status):
        """Validate that attendance status is Present or Absent."""
        if status not in VALID_STATUSES:
            raise ValidationError(
                "Attendance status must be Present or Absent.",
                field="status",
            )
