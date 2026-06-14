"""
Marks management screen.

Phase 17: Add, update, delete, and view marks with auto-calculated summaries.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from models.marks import DEFAULT_MAX_MARKS
from screens.error_handler import (
    handle_app_exception,
    handle_database_exception,
    show_operation_failed,
    show_validation_error,
)
from screens.ui_styles import (
    restore_window,
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_form_grid,
    configure_window,
    create_button_row,
    style_danger_button,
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
from services.attendance_service import lookup_student, refresh_student_cache
from services.activity_log_service import log_marks_updated
from services.notification_service import notification_service
from exceptions import AppError, DatabaseError, ValidationError
from services.marks_service import (
    add_mark,
    delete_mark,
    get_all_marks,
    get_student_marks_summary,
    refresh_marks_cache,
    update_mark,
)


class MarksWindow(QWidget):
    """Screen for managing student marks and viewing calculated grades."""

    COLUMN_HEADERS = [
        "ID",
        "Student ID",
        "Name",
        "Subject",
        "Marks",
        "Max Marks",
    ]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._selected_mark_id = None
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._initialize_data()

    def _setup_window(self):
        configure_window(
            self,
            "Marks - Student Management System",
            min_width=980,
            min_height=640,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Marks Management")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Manage subject marks with fast cache lookup and automatic grade calculation"
        )
        style_subtitle_label(self.subtitle_label)

        form_group = QGroupBox("Marks Form")
        self.student_id_label = QLabel("Student ID")
        style_field_label(self.student_id_label)
        self.student_id_input = QLineEdit()
        self.student_id_input.setPlaceholderText("Enter Student ID")
        style_line_edit(self.student_id_input)

        self.lookup_label = QLabel("Student: —")
        style_info_label(self.lookup_label)

        self.subject_label = QLabel("Subject")
        style_field_label(self.subject_label)
        self.subject_input = QLineEdit()
        self.subject_input.setPlaceholderText("e.g. Mathematics")
        style_line_edit(self.subject_input)

        self.marks_label = QLabel("Marks")
        style_field_label(self.marks_label)
        self.marks_spin = QSpinBox()
        self.marks_spin.setRange(0, DEFAULT_MAX_MARKS)
        self.marks_spin.setValue(0)
        style_form_control(self.marks_spin)

        form_grid = QGridLayout()
        configure_form_grid(form_grid)
        form_grid.addWidget(self.student_id_label, 0, 0, Qt.AlignRight)
        form_grid.addWidget(self.student_id_input, 0, 1)
        form_grid.addWidget(self.lookup_label, 1, 1)
        form_grid.addWidget(self.subject_label, 2, 0, Qt.AlignRight)
        form_grid.addWidget(self.subject_input, 2, 1)
        form_grid.addWidget(self.marks_label, 3, 0, Qt.AlignRight)
        form_grid.addWidget(self.marks_spin, 3, 1)

        self.add_button = QPushButton("Add Marks")
        self.update_button = QPushButton("Update Marks")
        self.delete_button = QPushButton("Delete Marks")
        self.clear_button = QPushButton("Clear")
        self.refresh_button = QPushButton("Refresh")
        style_primary_button(self.add_button)
        style_secondary_button(self.update_button)
        style_danger_button(self.delete_button)
        style_secondary_button(self.clear_button)
        style_secondary_button(self.refresh_button)

        form_buttons = create_button_row(
            self.add_button,
            self.update_button,
            self.delete_button,
            self.clear_button,
            self.refresh_button,
        )

        form_layout = QVBoxLayout()
        form_layout.addLayout(form_grid)
        form_layout.addLayout(form_buttons)
        form_group.setLayout(form_layout)

        summary_group = QGroupBox("Auto Calculated Summary")
        self.summary_label = QLabel("Total: — | Percentage: — | Grade: —")
        style_summary_label(self.summary_label)
        summary_layout = QVBoxLayout()
        summary_layout.addWidget(self.summary_label)
        summary_group.setLayout(summary_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMN_HEADERS))
        self.table.setHorizontalHeaderLabels(self.COLUMN_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        configure_content_table(self.table, stretch_column=2)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(form_group)
        main_layout.addWidget(summary_group)
        main_layout.addWidget(self.table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.student_id_input.textChanged.connect(self._update_lookup_and_summary)
        self.add_button.clicked.connect(self._handle_add)
        self.update_button.clicked.connect(self._handle_update)
        self.delete_button.clicked.connect(self._handle_delete)
        self.clear_button.clicked.connect(self._handle_clear)
        self.refresh_button.clicked.connect(self._load_marks)
        self.table.itemSelectionChanged.connect(self._load_selected_row)

    def _initialize_data(self):
        try:
            refresh_student_cache()
            refresh_marks_cache()
            self._load_marks()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)

    def _update_lookup_and_summary(self):
        student_id = self.student_id_input.text().strip()
        if not student_id:
            self.lookup_label.setText("Student: —")
            self.summary_label.setText("Total: — | Percentage: — | Grade: —")
            return

        student = lookup_student(student_id)
        if student is None:
            self.lookup_label.setText(f"Student: Not found for ID '{student_id}'")
            style_lookup_error(self.lookup_label)
            self.summary_label.setText("Total: — | Percentage: — | Grade: —")
            return

        self.lookup_label.setText(f"Student: {student.name} ({student.course})")
        style_lookup_success(self.lookup_label)

        summary = get_student_marks_summary(student_id)
        if not summary["max_total"]:
            self.summary_label.setText("Total: 0 | Percentage: 0.0% | Grade: F")
            return

        self.summary_label.setText(
            "Total: {total}/{max_total} | Percentage: {percentage}% | Grade: {grade}".format(
                total=int(summary["total"]) if summary["total"].is_integer() else summary["total"],
                max_total=summary["max_total"],
                percentage=summary["percentage"],
                grade=summary["grade"],
            )
        )

    def _populate_table(self, records):
        self.table.setRowCount(len(records))
        for row_index, record in enumerate(records):
            values = [
                str(record.id),
                record.student_id,
                record.student_name,
                record.subject,
                str(record.marks),
                str(record.max_marks),
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _load_marks(self):
        try:
            refresh_marks_cache()
            records = get_all_marks()
            self._populate_table(records)
            self._update_lookup_and_summary()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def _load_selected_row(self):
        row = self.table.currentRow()
        if row < 0:
            return

        self._selected_mark_id = int(self.table.item(row, 0).text())
        self.student_id_input.setText(self.table.item(row, 1).text())
        self.subject_input.setText(self.table.item(row, 3).text())
        self.marks_spin.setValue(int(float(self.table.item(row, 4).text())))

    def _focus_validation_field(self, field_name):
        field_map = {
            "student_id": self.student_id_input,
            "subject": self.subject_input,
            "marks": self.marks_spin,
        }
        widget = field_map.get(field_name)
        if widget is not None:
            widget.setFocus()

    def _handle_add(self):
        student_id = self.student_id_input.text().strip()
        subject = self.subject_input.text().strip()
        marks = self.marks_spin.value()

        try:
            add_mark(student_id, subject, marks)
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError):
                self._focus_validation_field(error.field)
            return
        except sqlite3.IntegrityError:
            show_validation_error(
                self,
                f"Marks for subject '{subject}' already exist for this student.",
            )
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        log_marks_updated(student_id, subject, marks)
        notification_service.notify_marks_updated(student_id, subject, marks)

        QMessageBox.information(self, "Success", "Marks added successfully.")
        self._handle_clear()
        self._load_marks()

    def _handle_update(self):
        subject = self.subject_input.text().strip()
        marks = self.marks_spin.value()

        try:
            updated = update_mark(self._selected_mark_id, subject, marks)
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError):
                self._focus_validation_field(error.field)
            return
        except sqlite3.IntegrityError:
            show_validation_error(
                self,
                f"Another record already uses subject '{subject}' for this student.",
            )
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        if not updated:
            show_operation_failed(
                self,
                "Update Failed",
                "The selected marks record could not be found.",
            )
            self._load_marks()
            return

        log_marks_updated(self.student_id_input.text().strip(), subject, marks)
        notification_service.notify_marks_updated(
            self.student_id_input.text().strip(),
            subject,
            marks,
        )

        QMessageBox.information(self, "Success", "Marks updated successfully.")
        self._handle_clear()
        self._load_marks()

    def _handle_delete(self):
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete the selected marks record?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            delete_mark(self._selected_mark_id)
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError):
                self._focus_validation_field(error.field)
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(self, "Deleted", "Marks record deleted successfully.")
        self._handle_clear()
        self._load_marks()

    def _handle_clear(self):
        self._selected_mark_id = None
        self.student_id_input.clear()
        self.subject_input.clear()
        self.marks_spin.setValue(0)
        self.table.clearSelection()
        self.student_id_input.setFocus()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
