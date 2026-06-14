"""
Student validator.

Phase 42: Validates student form data using dedicated email and phone validators.
"""

from exceptions import ValidationError
from validators.email_validator import EmailValidator
from validators.phone_validator import PhoneValidator


class StudentValidator:
    """Validates student CRUD input according to business rules."""

    def __init__(self, email_validator=None, phone_validator=None):
        self._email_validator = email_validator or EmailValidator()
        self._phone_validator = phone_validator or PhoneValidator()

    def validate(
        self,
        student_id,
        name,
        email="",
        phone="",
        course="",
    ):
        """
        Validate student field values.

        Returns:
            dict with normalized field values.

        Raises:
            ValidationError: If any field fails validation.
        """
        normalized_id = (student_id or "").strip()
        normalized_name = (name or "").strip()
        normalized_course = (course or "").strip()

        if not normalized_id:
            raise ValidationError(
                "Student ID is required. Please enter a Student ID.",
                field="student_id",
            )

        if not normalized_name:
            raise ValidationError(
                "Name is required. Please enter the student's name.",
                field="name",
            )

        normalized_email = self._email_validator.validate(email)
        normalized_phone = self._phone_validator.validate(phone)

        return {
            "student_id": normalized_id,
            "name": normalized_name,
            "email": normalized_email,
            "phone": normalized_phone,
            "course": normalized_course,
        }

    def validate_student(self, student):
        """Validate a Student model instance."""
        return self.validate(
            student.student_id,
            student.name,
            student.email,
            student.phone,
            student.course,
        )
