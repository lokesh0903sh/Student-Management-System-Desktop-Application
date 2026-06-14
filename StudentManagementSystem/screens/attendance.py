"""
Attendance management screen.

Phase 16: Mark attendance, view history, search, and daily reports.
"""

import sqlite3

from PySide2.QtCore import QDate, Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDateEdit,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from models.attendance import ABSENT, PRESENT
from screens.error_handler import handle_app_exception, handle_database_exception
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_form_grid,
    configure_window,
    restore_window,
    create_button_row,
    style_field_label,
    style_form_control,
    style_info_label,
    style_line_edit,
    style_lookup_error,
    style_lookup_success,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.attendance_service import (
    get_attendance_history,
    get_daily_attendance_report,
    lookup_student,
    mark_attendance,
    refresh_student_cache,
    search_attendance,
)
from services.activity_log_service import log_attendance_updated
from services.notification_service import notification_service
from exceptions import AppError, DatabaseError, ValidationError


class AttendanceWindow(QWidget):
    """Screen for marking and reviewing student attendance."""

    COLUMN_HEADERS = ["ID", "Date", "Student ID", "Name", "Status"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._initialize_data()

    def _setup_window(self):
        configure_window(
            self,
            "Attendance - Student Management System",
            min_width=980,
            min_height=640,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Attendance Management")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Mark present/absent using fast student lookup and review attendance history"
        )
        style_subtitle_label(self.subtitle_label)

        mark_group = QGroupBox("Mark Attendance")
        self.mark_date_edit = QDateEdit()
        self.mark_date_edit.setCalendarPopup(True)
        self.mark_date_edit.setDate(QDate.currentDate())
        self.mark_date_edit.setDisplayFormat("yyyy-MM-dd")
        style_form_control(self.mark_date_edit)

        date_label = QLabel("Date")
        style_field_label(date_label)

        self.student_id_label = QLabel("Student ID")
        style_field_label(self.student_id_label)
        self.student_id_input = QLineEdit()
        self.student_id_input.setPlaceholderText("Enter Student ID (e.g. STU001)")
        style_line_edit(self.student_id_input)

        self.lookup_label = QLabel("Student: —")
        style_info_label(self.lookup_label)

        self.present_button = QPushButton("Mark Present")
        self.absent_button = QPushButton("Mark Absent")
        style_primary_button(self.present_button)
        style_secondary_button(self.absent_button)

        mark_grid = QGridLayout()
        configure_form_grid(mark_grid)
        mark_grid.addWidget(date_label, 0, 0, Qt.AlignRight)
        mark_grid.addWidget(self.mark_date_edit, 0, 1)
        mark_grid.addWidget(self.student_id_label, 1, 0, Qt.AlignRight)
        mark_grid.addWidget(self.student_id_input, 1, 1)
        mark_grid.addWidget(self.lookup_label, 2, 1)

        mark_buttons = create_button_row(self.present_button, self.absent_button)

        mark_layout = QVBoxLayout()
        mark_layout.addLayout(mark_grid)
        mark_layout.addLayout(mark_buttons)
        mark_group.setLayout(mark_layout)

        search_group = QGroupBox("Search Attendance")
        self.filter_date_checkbox = QCheckBox("Filter by date")
        self.search_date_edit = QDateEdit()
        self.search_date_edit.setCalendarPopup(True)
        self.search_date_edit.setDate(QDate.currentDate())
        self.search_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.search_date_edit.setEnabled(False)
        style_form_control(self.search_date_edit)

        self.search_student_label = QLabel("Student")
        style_field_label(self.search_student_label)
        self.search_student_input = QLineEdit()
        self.search_student_input.setPlaceholderText("Search by Student ID or Name")
        style_line_edit(self.search_student_input)

        self.search_button = QPushButton("Search")
        self.refresh_button = QPushButton("Refresh")
        self.daily_report_button = QPushButton("Daily Report")
        style_primary_button(self.search_button)
        style_secondary_button(self.refresh_button)
        style_secondary_button(self.daily_report_button)

        search_grid = QGridLayout()
        configure_form_grid(search_grid)
        search_grid.addWidget(self.filter_date_checkbox, 0, 0, Qt.AlignRight)
        search_grid.addWidget(self.search_date_edit, 0, 1)
        search_grid.addWidget(self.search_student_label, 1, 0, Qt.AlignRight)
        search_grid.addWidget(self.search_student_input, 1, 1)

        search_buttons = create_button_row(
            self.search_button,
            self.refresh_button,
            self.daily_report_button,
        )

        search_layout = QVBoxLayout()
        search_layout.addLayout(search_grid)
        search_layout.addLayout(search_buttons)
        search_group.setLayout(search_layout)

        self.report_label = QLabel("Daily Report: —")
        style_summary_label(self.report_label)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMN_HEADERS))
        self.table.setHorizontalHeaderLabels(self.COLUMN_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(False)
        configure_content_table(self.table, stretch_column=3)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(mark_group)
        main_layout.addWidget(search_group)
        main_layout.addWidget(self.report_label)
        main_layout.addWidget(self.table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.student_id_input.textChanged.connect(self._update_student_lookup)
        self.present_button.clicked.connect(lambda: self._handle_mark(PRESENT))
        self.absent_button.clicked.connect(lambda: self._handle_mark(ABSENT))
        self.filter_date_checkbox.toggled.connect(self.search_date_edit.setEnabled)
        self.search_button.clicked.connect(self._handle_search)
        self.refresh_button.clicked.connect(self._load_history)
        self.daily_report_button.clicked.connect(self._handle_daily_report)

    def _initialize_data(self):
        try:
            refresh_student_cache()
            self._load_history()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)

    def _format_qdate(self, qdate):
        return qdate.toString("yyyy-MM-dd")

    def _update_student_lookup(self):
        student_id = self.student_id_input.text().strip()
        if not student_id:
            self.lookup_label.setText("Student: —")
            return

        student = lookup_student(student_id)
        if student is None:
            self.lookup_label.setText(f"Student: Not found for ID '{student_id}'")
            style_lookup_error(self.lookup_label)
            return

        self.lookup_label.setText(f"Student: {student.name} ({student.course})")
        style_lookup_success(self.lookup_label)

    def _handle_mark(self, status):
        student_id = self.student_id_input.text().strip()
        attendance_date = self._format_qdate(self.mark_date_edit.date())

        try:
            record = mark_attendance(student_id, attendance_date, status)
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError) and error.field == "student_id":
                self.student_id_input.setFocus()
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        log_attendance_updated(record.student_id, record.attendance_date, record.status)
        notification_service.notify_attendance_updated(
            record.student_id,
            record.attendance_date,
            record.status,
        )

        QMessageBox.information(
            self,
            "Attendance Saved",
            (
                f"{record.student_name} marked {record.status} "
                f"on {record.attendance_date}."
            ),
        )
        self._load_history()
        self._handle_daily_report()

    def _populate_table(self, records):
        self.table.setRowCount(len(records))
        for row_index, record in enumerate(records):
            values = [
                str(record.id),
                record.attendance_date,
                record.student_id,
                record.student_name,
                record.status,
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _load_history(self):
        self.search_student_input.clear()
        self.filter_date_checkbox.setChecked(False)
        try:
            records = get_attendance_history()
            self._populate_table(records)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def _handle_search(self):
        attendance_date = None
        if self.filter_date_checkbox.isChecked():
            attendance_date = self._format_qdate(self.search_date_edit.date())

        student_query = self.search_student_input.text().strip()

        try:
            records = search_attendance(
                attendance_date=attendance_date,
                student_query=student_query or None,
            )
            self._populate_table(records)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def _handle_daily_report(self):
        report_date = self._format_qdate(self.search_date_edit.date())
        if not self.filter_date_checkbox.isChecked():
            report_date = self._format_qdate(self.mark_date_edit.date())

        try:
            report = get_daily_attendance_report(report_date)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self.report_label.setText(
            "Daily Report for {date}: Present = {present}, Absent = {absent}, "
            "Total Marked = {total}".format(
                date=report["date"],
                present=report["present"],
                absent=report["absent"],
                total=report["total_marked"],
            )
        )
        self._populate_table(report["records"])

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
