"""
Email validator.

Phase 42: Validates student email format outside the UI layer.
"""

import re

from exceptions import ValidationError

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


class EmailValidator:
    """Validates optional email addresses for student records."""

    def validate(self, email):
        """
        Validate email format when a value is provided.

        Returns:
            Normalized email string (may be empty).

        Raises:
            ValidationError: If email is present but invalid.
        """
        normalized = (email or "").strip()
        if not normalized:
            return normalized

        if not EMAIL_PATTERN.match(normalized):
            raise ValidationError(
                "Invalid email format. Please enter a valid email address "
                "(e.g. student@example.com).",
                field="email",
            )

        return normalized
