"""
Validation-related exceptions.

Phase 41: Input and configuration validation failures.
"""

from exceptions.base import AppError


class ValidationError(AppError):
    """Raised when input or configuration values fail validation rules."""

    def __init__(self, message="Validation failed.", field=None):
        super().__init__(message)
        self.field = field


class SettingsError(ValidationError):
    """Raised when application settings cannot be loaded, validated, or saved."""

    def __init__(self, message="Unable to complete the settings operation."):
        super().__init__(message)
