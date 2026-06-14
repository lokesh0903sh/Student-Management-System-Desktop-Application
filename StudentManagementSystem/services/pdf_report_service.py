"""
PDF report service layer.

Phase 28: Generate student, attendance, and marks PDF reports using ReportLab.
Reuses list-based data preparation from the report service transform layer.
"""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from exceptions import DatabaseError, ReportExportError
from services.report_service import (
    ensure_exports_dir,
    get_exports_dir,
    transform_attendance_to_rows,
    transform_marks_to_rows,
    transform_students_to_rows,
)

STUDENT_PDF_FIELDS = [
    "student_id",
    "name",
    "email",
    "phone",
    "course",
]

STUDENT_PDF_HEADERS = [
    "Student ID",
    "Name",
    "Email",
    "Phone",
    "Course",
]

ATTENDANCE_PDF_FIELDS = [
    "student_id",
    "student_name",
    "attendance_date",
    "status",
]

ATTENDANCE_PDF_HEADERS = [
    "Student ID",
    "Student Name",
    "Date",
    "Status",
]

MARKS_PDF_FIELDS = [
    "student_id",
    "student_name",
    "subject",
    "marks",
    "max_marks",
    "percentage",
]

MARKS_PDF_HEADERS = [
    "Student ID",
    "Student Name",
    "Subject",
    "Marks",
    "Max Marks",
    "Percentage",
]


def prepare_student_report_data():
    """
    Prepare student report rows as a list for PDF table generation.

    Data preparation flow:
    1. Transform database records into list[dict]
    2. Convert each dict into a list of cell values
    3. Prepend a header list to build list[list]

    Returns:
        List of row lists where index 0 contains column headers.
    """
    rows = transform_students_to_rows()
    filtered_rows = [
        {field: row.get(field, "") for field in STUDENT_PDF_FIELDS}
        for row in rows
    ]
    return _rows_to_table_list(filtered_rows, STUDENT_PDF_FIELDS, STUDENT_PDF_HEADERS)


def prepare_attendance_report_data():
    """Prepare attendance report data as a list of row lists for ReportLab."""
    rows = transform_attendance_to_rows()
    filtered_rows = [
        {field: row.get(field, "") for field in ATTENDANCE_PDF_FIELDS}
        for row in rows
    ]
    return _rows_to_table_list(filtered_rows, ATTENDANCE_PDF_FIELDS, ATTENDANCE_PDF_HEADERS)


def prepare_marks_report_data():
    """Prepare marks report data as a list of row lists for ReportLab."""
    rows = transform_marks_to_rows()
    filtered_rows = []
    for row in rows:
        filtered_rows.append(
            {
                "student_id": row.get("student_id", ""),
                "student_name": row.get("student_name", ""),
                "subject": row.get("subject", ""),
                "marks": row.get("marks", ""),
                "max_marks": row.get("max_marks", ""),
                "percentage": f"{row.get('percentage', 0.0)}%",
            }
        )
    return _rows_to_table_list(filtered_rows, MARKS_PDF_FIELDS, MARKS_PDF_HEADERS)


def _rows_to_table_list(rows, fields, headers):
    """Convert list[dict] rows into list[list] table data with a header row."""
    table_data = [headers]
    for row in rows:
        table_data.append([str(row.get(field, "")) for field in fields])
    return table_data


def build_default_pdf_path(prefix):
    """Build a timestamped default PDF path inside data/exports."""
    ensure_exports_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(get_exports_dir(), f"{prefix}_{timestamp}.pdf")


def _normalize_pdf_path(file_path, default_filename):
    if not file_path or not str(file_path).strip():
        raise ReportExportError("Please choose a destination file for the PDF report.")

    normalized_path = os.path.abspath(str(file_path).strip())
    if os.path.isdir(normalized_path):
        normalized_path = os.path.join(normalized_path, default_filename)

    if not normalized_path.lower().endswith(".pdf"):
        normalized_path = f"{normalized_path}.pdf"

    parent_dir = os.path.dirname(normalized_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    return normalized_path


def _build_table(table_data):
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def _generate_pdf_report(title, table_data, file_path, landscape_mode=False):
    """
    Generate a PDF report from prepared list-based table data.

    Report generation flow:
    1. Accept list[list] table data prepared by the service layer
    2. Build a ReportLab document with title and metadata
    3. Render the table and save the PDF file
    """
    if not table_data:
        table_data = [["No data available"]]

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.HexColor("#1a1a2e"),
    )
    meta_style = ParagraphStyle(
        "ReportMeta",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#666666"),
        spaceAfter=16,
    )

    story = [
        Paragraph(title, title_style),
        Paragraph(
            f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            meta_style,
        ),
        Paragraph(f"Total Records: {max(len(table_data) - 1, 0)}", meta_style),
        Spacer(1, 0.15 * inch),
        _build_table(table_data),
    ]

    page_size = landscape(A4) if landscape_mode else A4
    document = SimpleDocTemplate(
        file_path,
        pagesize=page_size,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    try:
        document.build(story)
    except Exception as error:
        raise ReportExportError("Unable to generate the PDF report file.") from error

    return file_path


def generate_student_report_pdf(file_path=None):
    """Generate a PDF report for all student records."""
    try:
        table_data = prepare_student_report_data()
    except DatabaseError as error:
        raise ReportExportError("Unable to load student data for PDF report.") from error

    destination = _normalize_pdf_path(
        file_path or build_default_pdf_path("student_report"),
        "student_report.pdf",
    )
    _generate_pdf_report("Student Report", table_data, destination, landscape_mode=False)
    return destination


def generate_attendance_report_pdf(file_path=None):
    """Generate a PDF report for all attendance records."""
    try:
        table_data = prepare_attendance_report_data()
    except DatabaseError as error:
        raise ReportExportError("Unable to load attendance data for PDF report.") from error

    destination = _normalize_pdf_path(
        file_path or build_default_pdf_path("attendance_report"),
        "attendance_report.pdf",
    )
    _generate_pdf_report(
        "Attendance Report",
        table_data,
        destination,
        landscape_mode=True,
    )
    return destination


def generate_marks_report_pdf(file_path=None):
    """Generate a PDF report for all marks records."""
    try:
        table_data = prepare_marks_report_data()
    except DatabaseError as error:
        raise ReportExportError("Unable to load marks data for PDF report.") from error

    destination = _normalize_pdf_path(
        file_path or build_default_pdf_path("marks_report"),
        "marks_report.pdf",
    )
    _generate_pdf_report("Marks Report", table_data, destination, landscape_mode=True)
    return destination


def get_pdf_report_summary():
    """
    Return record counts for each PDF report type.

    Useful for UI summaries before generation.
    """
    return {
        "students": len(transform_students_to_rows()),
        "attendance": len(transform_attendance_to_rows()),
        "marks": len(transform_marks_to_rows()),
    }
