"""
Phone validator.

Phase 42: Validates student phone numbers outside the UI layer.
"""

import re

from exceptions import ValidationError

PHONE_PATTERN = re.compile(r"^\d{10}$")


class PhoneValidator:
    """Validates optional 10-digit phone numbers for student records."""

    def validate(self, phone):
        """
        Validate phone format when a value is provided.

        Returns:
            Normalized phone string (may be empty).

        Raises:
            ValidationError: If phone is present but invalid.
        """
        normalized = (phone or "").strip()
        if not normalized:
            return normalized

        if not normalized.isdigit():
            raise ValidationError(
                "Invalid phone number. Phone must contain digits only.",
                field="phone",
            )

        if not PHONE_PATTERN.match(normalized):
            raise ValidationError(
                "Invalid phone number. Phone must be exactly 10 digits.",
                field="phone",
            )

        return normalized
