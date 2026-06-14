"""
PDF reports screen.

Phase 28: Generate student, attendance, and marks PDF reports using ReportLab.
"""

import sqlite3

from PySide2.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception, show_validation_error
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_window,
    restore_window,
    create_button_row,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from exceptions import DatabaseError, ReportExportError
from services.pdf_report_service import (
    build_default_pdf_path,
    generate_attendance_report_pdf,
    generate_marks_report_pdf,
    generate_student_report_pdf,
    get_pdf_report_summary,
)
from services.report_service import get_exports_dir


class PdfReportsWindow(QWidget):
    """Screen for generating PDF reports with ReportLab."""

    PDF_FILTER = "PDF Files (*.pdf)"

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._refresh_summary()

    def _setup_window(self):
        configure_window(
            self,
            "PDF Reports - Student Management System",
            min_width=760,
            min_height=520,
        )

    def _setup_ui(self):
        self.title_label = QLabel("PDF Reports")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Generate printable PDF reports using list-based data preparation"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("Report summary will appear here.")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.student_report_button = QPushButton("Student Report")
        self.attendance_report_button = QPushButton("Attendance Report")
        self.marks_report_button = QPushButton("Marks Report")
        style_primary_button(self.student_report_button)
        style_secondary_button(self.attendance_report_button)
        style_secondary_button(self.marks_report_button)

        action_layout = create_button_row(
            self.student_report_button,
            self.attendance_report_button,
            self.marks_report_button,
        )

        info_group = QGroupBox("Report Generation Flow")
        info_text = QLabel(
            "1. Load records from services\n"
            "2. Transform into list[dict]\n"
            "3. Prepare list[list] table data\n"
            "4. Render PDF tables with ReportLab"
        )
        info_text.setWordWrap(True)
        info_layout = QVBoxLayout()
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.summary_label)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.student_report_button.clicked.connect(self._handle_student_report)
        self.attendance_report_button.clicked.connect(self._handle_attendance_report)
        self.marks_report_button.clicked.connect(self._handle_marks_report)

    def _refresh_summary(self):
        try:
            summary = get_pdf_report_summary()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.summary_label.setText("Unable to load PDF report summary.")
            return

        self.summary_label.setText(
            "Ready to generate PDF reports:\n"
            f"- Student Report: {summary['students']} record(s)\n"
            f"- Attendance Report: {summary['attendance']} record(s)\n"
            f"- Marks Report: {summary['marks']} record(s)\n"
            f"Default folder: {get_exports_dir()}/"
        )

    def _choose_save_path(self, title, default_path):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            title,
            default_path,
            self.PDF_FILTER,
        )
        return file_path.strip() if file_path else ""

    def _show_success(self, destination):
        QMessageBox.information(
            self,
            "PDF Generated",
            f"PDF report saved successfully:\n{destination}",
        )

    def _handle_student_report(self):
        default_path = build_default_pdf_path("student_report")
        file_path = self._choose_save_path("Save Student Report PDF", default_path)
        if not file_path:
            return

        try:
            destination = generate_student_report_pdf(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_success(destination)

    def _handle_attendance_report(self):
        default_path = build_default_pdf_path("attendance_report")
        file_path = self._choose_save_path("Save Attendance Report PDF", default_path)
        if not file_path:
            return

        try:
            destination = generate_attendance_report_pdf(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_success(destination)

    def _handle_marks_report(self):
        default_path = build_default_pdf_path("marks_report")
        file_path = self._choose_save_path("Save Marks Report PDF", default_path)
        if not file_path:
            return

        try:
            destination = generate_marks_report_pdf(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_success(destination)

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
