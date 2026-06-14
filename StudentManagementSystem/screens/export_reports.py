"""
Excel export screen.

Phase 27: Export students, attendance, and marks to Excel using OpenPyXL.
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
    restore_window,
    BUTTON_SPACING,
    apply_window_layout,
    configure_window,
    create_button_row,
    create_toolbar_row,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from exceptions import DatabaseError, ReportExportError
from services.report_service import (
    build_default_export_path,
    export_all_reports_to_excel,
    export_attendance_to_excel,
    export_marks_to_excel,
    export_students_to_excel,
    get_exports_dir,
    transform_attendance_to_rows,
    transform_marks_to_rows,
    transform_students_to_rows,
)


class ExportReportsWindow(QWidget):
    """Screen for exporting report data to Excel workbooks."""

    EXCEL_FILTER = "Excel Workbook (*.xlsx)"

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
            "Excel Export - Student Management System",
            min_width=760,
            min_height=520,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Excel Export")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Export report data as Excel files using list-of-dictionaries transformation"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("Export summary will appear here.")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.export_students_button = QPushButton("Export Students")
        self.export_attendance_button = QPushButton("Export Attendance")
        self.export_marks_button = QPushButton("Export Marks")
        self.export_all_button = QPushButton("Export All Reports")
        style_primary_button(self.export_students_button)
        style_secondary_button(self.export_attendance_button)
        style_secondary_button(self.export_marks_button)
        style_primary_button(self.export_all_button)

        export_layout = create_toolbar_row(
            [
                self.export_students_button,
                self.export_attendance_button,
                self.export_marks_button,
            ],
            [self.export_all_button],
        )

        info_group = QGroupBox("Export Architecture")
        info_text = QLabel(
            "Service layer entities are transformed into list[dict] rows, then "
            "written to OpenPyXL worksheets. This separates data loading, row "
            "transformation, and file generation into clean layers."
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
        main_layout.addLayout(export_layout)
        main_layout.addWidget(info_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.export_students_button.clicked.connect(self._handle_export_students)
        self.export_attendance_button.clicked.connect(self._handle_export_attendance)
        self.export_marks_button.clicked.connect(self._handle_export_marks)
        self.export_all_button.clicked.connect(self._handle_export_all)

    def _refresh_summary(self):
        try:
            student_count = len(transform_students_to_rows())
            attendance_count = len(transform_attendance_to_rows())
            marks_count = len(transform_marks_to_rows())
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.summary_label.setText("Unable to load export summary.")
            return

        self.summary_label.setText(
            "Ready to export:\n"
            f"- Students: {student_count} row(s)\n"
            f"- Attendance: {attendance_count} row(s)\n"
            f"- Marks: {marks_count} row(s)\n"
            f"Default folder: {get_exports_dir()}/"
        )

    def _choose_save_path(self, title, default_path):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            title,
            default_path,
            self.EXCEL_FILTER,
        )
        return file_path.strip() if file_path else ""

    def _show_export_success(self, destination):
        QMessageBox.information(
            self,
            "Export Successful",
            f"Excel report saved successfully:\n{destination}",
        )

    def _handle_export_students(self):
        default_path = build_default_export_path("students")
        file_path = self._choose_save_path("Export Students to Excel", default_path)
        if not file_path:
            return

        try:
            destination = export_students_to_excel(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_export_success(destination)

    def _handle_export_attendance(self):
        default_path = build_default_export_path("attendance")
        file_path = self._choose_save_path("Export Attendance to Excel", default_path)
        if not file_path:
            return

        try:
            destination = export_attendance_to_excel(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_export_success(destination)

    def _handle_export_marks(self):
        default_path = build_default_export_path("marks")
        file_path = self._choose_save_path("Export Marks to Excel", default_path)
        if not file_path:
            return

        try:
            destination = export_marks_to_excel(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_export_success(destination)

    def _handle_export_all(self):
        default_path = build_default_export_path("student_management_report")
        file_path = self._choose_save_path("Export All Reports to Excel", default_path)
        if not file_path:
            return

        try:
            destination = export_all_reports_to_excel(file_path)
        except ReportExportError as error:
            show_validation_error(self, error.message)
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._show_export_success(destination)

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
