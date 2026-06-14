"""
Report export service layer.

Phase 27: Transform database records into list-of-dictionaries rows and
export them to Excel workbooks using OpenPyXL.
Phase 28: PDF generation reuses these transforms via pdf_report_service.
"""

import os
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font

from exceptions import DatabaseError, ReportExportError
from services.performance_service import (
    get_cached_attendance_report_rows,
    get_cached_marks_report_rows,
    get_cached_student_report_rows,
    refresh_report_data_cache,
)


def get_exports_dir():
    """Return the configured export directory from application configuration."""
    from services.config_service import get_export_path, load_config

    load_config()
    return get_export_path()


def ensure_exports_dir():
    """Create the configured folder for generated export files."""
    os.makedirs(get_exports_dir(), exist_ok=True)


STUDENT_EXPORT_COLUMNS = [
    "id",
    "student_id",
    "name",
    "email",
    "phone",
    "course",
]

ATTENDANCE_EXPORT_COLUMNS = [
    "id",
    "student_db_id",
    "student_id",
    "student_name",
    "attendance_date",
    "status",
]

MARKS_EXPORT_COLUMNS = [
    "id",
    "student_db_id",
    "student_id",
    "student_name",
    "subject",
    "marks",
    "max_marks",
    "percentage",
]


def transform_students_to_rows():
    """
    Transform Student model objects into export-ready dictionaries.

    Returns:
        List of dictionaries suitable for Excel row generation.
    """
    return get_cached_student_report_rows()


def transform_attendance_to_rows():
    """
    Transform Attendance records into export-ready dictionaries.

    Returns:
        List of dictionaries suitable for Excel row generation.
    """
    return get_cached_attendance_report_rows()


def transform_marks_to_rows():
    """
    Transform Mark records into export-ready dictionaries with percentage.

    Data transformation adds a derived `percentage` field so the exported
    spreadsheet includes both raw marks and normalized performance values.

    Returns:
        List of dictionaries suitable for Excel row generation.
    """
    return get_cached_marks_report_rows()


def warm_report_cache():
    """Preload the batched report cache before export operations."""
    refresh_report_data_cache()


def _normalize_export_path(file_path, default_filename):
    if not file_path or not str(file_path).strip():
        raise ReportExportError("Please choose a destination file for the export.")

    normalized_path = os.path.abspath(str(file_path).strip())
    if os.path.isdir(normalized_path):
        normalized_path = os.path.join(normalized_path, default_filename)

    if not normalized_path.lower().endswith(".xlsx"):
        normalized_path = f"{normalized_path}.xlsx"

    parent_dir = os.path.dirname(normalized_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    return normalized_path


def _write_header_row(worksheet, columns):
    worksheet.append(columns)
    for cell in worksheet[worksheet.max_row]:
        cell.font = Font(bold=True)


def _write_dict_rows(worksheet, rows, columns):
    _write_header_row(worksheet, columns)
    for row in rows:
        worksheet.append([row.get(column, "") for column in columns])


def _autosize_columns(worksheet):
    for column_cells in worksheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            max_length = max(max_length, len(value))
        worksheet.column_dimensions[column_letter].width = min(max_length + 2, 40)


def _workbook_from_rows(sheet_title, rows, columns):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = sheet_title[:31]
    _write_dict_rows(worksheet, rows, columns)
    _autosize_columns(worksheet)
    return workbook


def _save_workbook(workbook, file_path):
    try:
        workbook.save(file_path)
    except OSError as error:
        raise ReportExportError("Unable to save the Excel report file.") from error


def build_default_export_path(prefix):
    ensure_exports_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(get_exports_dir(), f"{prefix}_{timestamp}.xlsx")


def export_students_to_excel(file_path=None):
    """
    Export all student records to an Excel workbook.

    Export architecture:
    1. Load entities from the service layer
    2. Transform to list[dict]
    3. Write rows to OpenPyXL worksheet
    """
    try:
        warm_report_cache()
        rows = transform_students_to_rows()
    except DatabaseError as error:
        raise ReportExportError("Unable to load student data for export.") from error

    destination = _normalize_export_path(
        file_path or build_default_export_path("students"),
        "students_export.xlsx",
    )
    workbook = _workbook_from_rows("Students", rows, STUDENT_EXPORT_COLUMNS)
    _save_workbook(workbook, destination)
    return destination


def export_attendance_to_excel(file_path=None):
    """Export all attendance records to an Excel workbook."""
    try:
        warm_report_cache()
        rows = transform_attendance_to_rows()
    except DatabaseError as error:
        raise ReportExportError("Unable to load attendance data for export.") from error

    destination = _normalize_export_path(
        file_path or build_default_export_path("attendance"),
        "attendance_export.xlsx",
    )
    workbook = _workbook_from_rows("Attendance", rows, ATTENDANCE_EXPORT_COLUMNS)
    _save_workbook(workbook, destination)
    return destination


def export_marks_to_excel(file_path=None):
    """Export all marks records to an Excel workbook."""
    try:
        warm_report_cache()
        rows = transform_marks_to_rows()
    except DatabaseError as error:
        raise ReportExportError("Unable to load marks data for export.") from error

    destination = _normalize_export_path(
        file_path or build_default_export_path("marks"),
        "marks_export.xlsx",
    )
    workbook = _workbook_from_rows("Marks", rows, MARKS_EXPORT_COLUMNS)
    _save_workbook(workbook, destination)
    return destination


def export_all_reports_to_excel(file_path=None):
    """
    Export students, attendance, and marks into one multi-sheet workbook.

    Each sheet is populated from its own transformed list-of-dictionaries dataset.
    """
    try:
        warm_report_cache()
        student_rows = transform_students_to_rows()
        attendance_rows = transform_attendance_to_rows()
        marks_rows = transform_marks_to_rows()
    except DatabaseError as error:
        raise ReportExportError("Unable to load report data for export.") from error

    destination = _normalize_export_path(
        file_path or build_default_export_path("student_management_report"),
        "student_management_report.xlsx",
    )

    workbook = Workbook()
    students_sheet = workbook.active
    students_sheet.title = "Students"
    _write_dict_rows(students_sheet, student_rows, STUDENT_EXPORT_COLUMNS)
    _autosize_columns(students_sheet)

    attendance_sheet = workbook.create_sheet("Attendance")
    _write_dict_rows(attendance_sheet, attendance_rows, ATTENDANCE_EXPORT_COLUMNS)
    _autosize_columns(attendance_sheet)

    marks_sheet = workbook.create_sheet("Marks")
    _write_dict_rows(marks_sheet, marks_rows, MARKS_EXPORT_COLUMNS)
    _autosize_columns(marks_sheet)

    _save_workbook(workbook, destination)
    return destination
