"""
Operational exceptions for exports, backups, and reports.

Phase 41: Additional domain errors kept under the shared AppError hierarchy.
"""

from exceptions.base import AppError


class ReportExportError(AppError):
    """Raised when an Excel or PDF report cannot be generated or saved."""

    def __init__(self, message="Unable to export the requested report."):
        super().__init__(message)


class BackupRestoreError(AppError):
    """Raised when a database backup or restore operation fails."""

    def __init__(self, message="Unable to complete the backup or restore operation."):
        super().__init__(message)
