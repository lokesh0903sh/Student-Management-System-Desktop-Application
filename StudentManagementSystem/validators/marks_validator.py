"""
Marks validator.

Phase 42: Validates marks input outside the UI layer.
"""

from models.marks import DEFAULT_MAX_MARKS
from exceptions import ValidationError


class MarksValidator:
    """Validates marks CRUD input according to business rules."""

    def validate_add(self, student_id, subject, marks, max_marks=DEFAULT_MAX_MARKS):
        """
        Validate inputs for creating a marks record.

        Returns:
            dict with normalized values.

        Raises:
            ValidationError: If any value is invalid.
        """
        normalized_id = (student_id or "").strip()
        normalized_subject = (subject or "").strip()

        if not normalized_id:
            raise ValidationError("Student ID is required.", field="student_id")

        if not normalized_subject:
            raise ValidationError("Subject is required.", field="subject")

        self._validate_score(normalized_subject, marks, max_marks)

        return {
            "student_id": normalized_id,
            "subject": normalized_subject,
            "marks": marks,
            "max_marks": max_marks,
        }

    def validate_update(self, subject, marks, max_marks=DEFAULT_MAX_MARKS):
        """Validate inputs for updating an existing marks record."""
        normalized_subject = (subject or "").strip()

        if not normalized_subject:
            raise ValidationError("Subject is required.", field="subject")

        self._validate_score(normalized_subject, marks, max_marks)

        return {
            "subject": normalized_subject,
            "marks": marks,
            "max_marks": max_marks,
        }

    def validate_mark_id(self, mark_id, message=None):
        """Validate that a marks record id was selected for update/delete."""
        if mark_id is None:
            raise ValidationError(
                message or "Please select a marks record to update.",
                field="mark_id",
            )

    @staticmethod
    def _validate_score(subject, marks, max_marks):
        if marks < 0 or marks > max_marks:
            raise ValidationError(
                f"Marks must be between 0 and {max_marks}.",
                field="marks",
            )
