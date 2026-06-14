"""
Student list screen.

Phase 9: Display all students in a table.
Phase 10: Search by student ID or name.
Phase 11: Edit student via form.
Phase 12: Delete student with confirmation dialog.
Phase 13: Robust database error handling.
Phase 14: Improved table layout, spacing, and button styling.
Phase 21: Undo last deleted student using LIFO stack.
Phase 24: Advanced search with dictionary cache and attendance/grade filters.
Phase 43: Paginated student list with configurable page size from config.json.
Phase 52: Soft delete and restore — view deleted students and recover records.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QCheckBox,
    QFrame,
    QGridLayout,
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

from screens.error_handler import (
    handle_app_exception,
    handle_database_exception,
    handle_duplicate_student_error,
    show_operation_failed,
    show_validation_error,
)
from screens.ui_styles import (
    BUTTON_SPACING,
    FORM_GRID_H_SPACING,
    FORM_GRID_V_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_filter_grid,
    configure_window,
    show_window,
    restore_window,
    create_button_row,
    create_toolbar_row,
    style_danger_button,
    style_field_label,
    style_filter_control,
    style_filter_line_edit,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.activity_log_service import log_student_deleted
from services.advanced_search_service import (
    get_search_entries_paginated,
    invalidate_search_cache,
)
from services.notification_service import notification_service
from exceptions import AppError, DatabaseError, DuplicateStudentError, ValidationError
from services.student_service import (
    delete_student,
    get_deleted_students_paginated,
    get_student_by_id,
    restore_student,
)
from services.undo_service import (
    can_undo_delete,
    push_deleted_student,
    undo_last_deleted_student,
)


class StudentListWindow(QWidget):
    """Screen that displays all student records in a table."""

    COLUMN_HEADERS = [
        "ID",
        "Student ID",
        "Name",
        "Email",
        "Phone",
        "Course",
        "Attendance",
        "Grade",
    ]

    DELETED_COLUMN_HEADERS = [
        "ID",
        "Student ID",
        "Name",
        "Email",
        "Phone",
        "Course",
        "Deleted At",
        "Status",
    ]

    ATTENDANCE_FILTER_OPTIONS = ["All", "Present", "Absent"]
    GRADE_FILTER_OPTIONS = ["All", "A+", "A", "B", "C", "D", "F"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._current_page = 1
        self._show_deleted = False
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_students()

    def _setup_window(self):
        configure_window(
            self,
            "Student List - Student Management System",
            min_width=1080,
            min_height=640,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Student List")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Browse, search, filter, edit, and delete student records"
        )
        style_subtitle_label(self.subtitle_label)

        self.student_id_search_input = QLineEdit()
        self.student_id_search_input.setPlaceholderText("Search by Student ID")
        style_filter_line_edit(self.student_id_search_input)

        self.name_search_input = QLineEdit()
        self.name_search_input.setPlaceholderText("Search by Name")
        style_filter_line_edit(self.name_search_input)

        self.course_search_input = QLineEdit()
        self.course_search_input.setPlaceholderText("Search by Course")
        style_filter_line_edit(self.course_search_input)

        self.attendance_filter = QComboBox()
        self.attendance_filter.addItems(self.ATTENDANCE_FILTER_OPTIONS)
        style_filter_control(self.attendance_filter)

        self.grade_filter = QComboBox()
        self.grade_filter.addItems(self.GRADE_FILTER_OPTIONS)
        style_filter_control(self.grade_filter)

        self.search_button = QPushButton("Search")
        self.clear_filters_button = QPushButton("Clear Filters")
        self.show_deleted_checkbox = QCheckBox("Show Deleted Students")
        style_primary_button(self.search_button)
        style_secondary_button(self.clear_filters_button)

        student_id_label = QLabel("Student ID")
        name_label = QLabel("Name")
        course_label = QLabel("Course")
        attendance_label = QLabel("Attendance")
        grade_label = QLabel("Grade")
        for label in (
            student_id_label,
            name_label,
            course_label,
            attendance_label,
            grade_label,
        ):
            style_field_label(label)

        search_grid = QGridLayout()
        configure_filter_grid(search_grid, pair_count=2)

        search_grid.addWidget(student_id_label, 0, 0)
        search_grid.addWidget(self.student_id_search_input, 0, 1)
        search_grid.addWidget(name_label, 0, 2)
        search_grid.addWidget(self.name_search_input, 0, 3)
        search_grid.addWidget(course_label, 1, 0)
        search_grid.addWidget(self.course_search_input, 1, 1)
        search_grid.addWidget(attendance_label, 1, 2)
        search_grid.addWidget(self.attendance_filter, 1, 3)
        search_grid.addWidget(grade_label, 2, 0)
        search_grid.addWidget(self.grade_filter, 2, 1)

        search_actions = create_button_row(
            self.search_button,
            self.clear_filters_button,
            self.show_deleted_checkbox,
        )
        search_grid.addLayout(search_actions, 2, 2, 1, 2)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMN_HEADERS))
        self.table.setHorizontalHeaderLabels(self.COLUMN_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(True)
        self.table.setSortingEnabled(False)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft)
        self.table.horizontalHeader().setStretchLastSection(False)
        configure_content_table(self.table, stretch_column=2)

        self.refresh_button = QPushButton("Refresh")
        self.edit_button = QPushButton("Edit")
        self.delete_button = QPushButton("Delete")
        self.restore_button = QPushButton("Restore Student")
        self.undo_button = QPushButton("Undo Last Deleted")
        style_secondary_button(self.refresh_button)
        style_secondary_button(self.edit_button)
        style_danger_button(self.delete_button)
        style_primary_button(self.restore_button)
        style_primary_button(self.undo_button)
        self.restore_button.setVisible(False)

        button_layout = create_button_row(
            self.refresh_button,
            self.edit_button,
            self.delete_button,
            self.restore_button,
            self.undo_button,
        )

        table_frame = QFrame()
        table_frame.setFrameShape(QFrame.NoFrame)
        table_layout = QVBoxLayout()
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.addWidget(self.table)
        table_frame.setLayout(table_layout)

        self.previous_page_button = QPushButton("Previous Page")
        self.next_page_button = QPushButton("Next Page")
        style_secondary_button(self.previous_page_button)
        style_secondary_button(self.next_page_button)

        self.page_info_label = QLabel("")
        self.page_info_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        style_summary_label(self.page_info_label)

        pagination_layout = create_toolbar_row(
            [self.previous_page_button, self.next_page_button],
            [self.page_info_label],
        )

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addLayout(search_grid)
        main_layout.addWidget(table_frame, stretch=1)
        main_layout.addSpacing(8)
        main_layout.addLayout(pagination_layout)
        main_layout.addSpacing(8)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.search_button.clicked.connect(self._handle_search)
        self.clear_filters_button.clicked.connect(self._handle_clear_filters)
        self.student_id_search_input.returnPressed.connect(self._handle_search)
        self.name_search_input.returnPressed.connect(self._handle_search)
        self.course_search_input.returnPressed.connect(self._handle_search)
        self.refresh_button.clicked.connect(self._load_students)
        self.previous_page_button.clicked.connect(self._handle_previous_page)
        self.next_page_button.clicked.connect(self._handle_next_page)
        self.edit_button.clicked.connect(self._handle_edit)
        self.delete_button.clicked.connect(self._handle_delete)
        self.restore_button.clicked.connect(self._handle_restore)
        self.undo_button.clicked.connect(self._handle_undo)
        self.show_deleted_checkbox.stateChanged.connect(self._handle_show_deleted_changed)
        self._update_action_buttons()
        self._update_undo_button_state()

    def _update_action_buttons(self):
        showing_deleted = self._show_deleted
        self.edit_button.setVisible(not showing_deleted)
        self.delete_button.setVisible(not showing_deleted)
        self.restore_button.setVisible(showing_deleted)
        self.undo_button.setVisible(not showing_deleted)
        self.search_button.setEnabled(not showing_deleted)
        self.student_id_search_input.setEnabled(not showing_deleted)
        self.name_search_input.setEnabled(not showing_deleted)
        self.course_search_input.setEnabled(not showing_deleted)
        self.attendance_filter.setEnabled(not showing_deleted)
        self.grade_filter.setEnabled(not showing_deleted)

    def _set_table_headers(self):
        headers = (
            self.DELETED_COLUMN_HEADERS
            if self._show_deleted
            else self.COLUMN_HEADERS
        )
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

    def _update_undo_button_state(self):
        self.undo_button.setEnabled(can_undo_delete())

    def _get_filter_value(self, combo_box):
        value = combo_box.currentText().strip()
        if value == "All":
            return ""
        return value

    def _get_search_criteria(self):
        return {
            "student_id": self.student_id_search_input.text().strip(),
            "name": self.name_search_input.text().strip(),
            "course": self.course_search_input.text().strip(),
            "attendance_status": self._get_filter_value(self.attendance_filter),
            "grade": self._get_filter_value(self.grade_filter),
        }

    def _populate_table(self, search_entries):
        """Fill the table with enriched search cache entries."""
        self._set_table_headers()
        self.table.setRowCount(len(search_entries))

        for row_index, entry in enumerate(search_entries):
            student = entry["student"]
            if self._show_deleted:
                values = [
                    str(student.id),
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    student.course,
                    student.deleted_at or "-",
                    "Deleted",
                ]
            else:
                values = [
                    str(student.id),
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    student.course,
                    entry["latest_attendance_status"] or "-",
                    entry["grade"] or "-",
                ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.table.setItem(row_index, column_index, item)

        self.table.resizeColumnsToContents()

    def _clear_table(self):
        self.table.setRowCount(0)

    def _update_pagination_controls(self, page_result):
        self.previous_page_button.setEnabled(page_result["has_previous"])
        self.next_page_button.setEnabled(page_result["has_next"])

        if page_result["total_count"] == 0:
            self.page_info_label.setText(
                f"No records found (page size: {page_result['page_size']})"
            )
            return

        self.page_info_label.setText(
            f"Page {page_result['page']} of {page_result['total_pages']} "
            f"({page_result['start_index']}-{page_result['end_index']} "
            f"of {page_result['total_count']} records, "
            f"{page_result['page_size']} per page)"
        )

    def _load_page(self, page=None):
        """Load one page of student records using config-driven page size."""
        if page is not None:
            self._current_page = page

        try:
            if self._show_deleted:
                page_result = get_deleted_students_paginated(page=self._current_page)
            else:
                criteria = self._get_search_criteria()
                page_result = get_search_entries_paginated(
                    page=self._current_page,
                    **criteria,
                )
            self._current_page = page_result["page"]
            self._populate_table(page_result["items"])
            self._update_pagination_controls(page_result)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._clear_table()
            self.previous_page_button.setEnabled(False)
            self.next_page_button.setEnabled(False)
            self.page_info_label.setText("Unable to load records.")

    def refresh_table(self):
        """Reload table data, preserving active search, filters, and page."""
        self._load_page()

    def _load_students(self):
        """Reload all students from the search cache into the table."""
        self._handle_clear_filters()

    def _handle_show_deleted_changed(self, state):
        self._show_deleted = state == Qt.Checked
        self._update_action_buttons()
        self._load_page(page=1)

    def _handle_search(self):
        """Search and filter students using the in-memory dictionary cache."""
        self._load_page(page=1)

    def _handle_clear_filters(self):
        """Reset search fields and reload the full cached student list."""
        self.student_id_search_input.clear()
        self.name_search_input.clear()
        self.course_search_input.clear()
        self.attendance_filter.setCurrentIndex(0)
        self.grade_filter.setCurrentIndex(0)

        try:
            invalidate_search_cache()
            self._load_page(page=1)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._clear_table()
            self.previous_page_button.setEnabled(False)
            self.next_page_button.setEnabled(False)
            self.page_info_label.setText("Unable to load records.")

    def _handle_previous_page(self):
        if self._current_page > 1:
            self._load_page(self._current_page - 1)

    def _handle_next_page(self):
        self._load_page(self._current_page + 1)

    def _get_selected_database_id(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            return None

        id_item = self.table.item(current_row, 0)
        if id_item is None:
            return None

        try:
            return int(id_item.text())
        except ValueError:
            show_validation_error(
                self,
                "The selected row contains an invalid record ID.",
            )
            return None

    def _handle_edit(self):
        student_db_id = self._get_selected_database_id()
        if student_db_id is None:
            show_validation_error(
                self,
                "Please select a student row to edit.",
            )
            return

        try:
            student = get_student_by_id(student_db_id)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        if student is None:
            show_operation_failed(
                self,
                "Record Not Found",
                "The selected student could not be found. The list will be refreshed.",
            )
            self.refresh_table()
            return

        from screens.student_form import StudentFormWindow

        self._student_form = StudentFormWindow(student_list=self, student=student)
        show_window(self._student_form)
        self.hide()

    def _handle_delete(self):
        student_db_id = self._get_selected_database_id()
        if student_db_id is None:
            show_validation_error(
                self,
                "Please select a student row to delete.",
            )
            return

        try:
            student = get_student_by_id(student_db_id)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        if student is None:
            show_operation_failed(
                self,
                "Record Not Found",
                "The selected student could not be found. The list will be refreshed.",
            )
            self.refresh_table()
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            (
                f"Are you sure you want to delete student '{student.name}' "
                f"(Student ID: {student.student_id})?\n\n"
                "The record will be soft-deleted and can be restored later "
                "from Show Deleted Students or Undo Last Deleted."
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if reply != QMessageBox.Yes:
            return

        try:
            delete_student(student_db_id)
        except AppError as error:
            handle_app_exception(self, error)
            self.refresh_table()
            self._update_undo_button_state()
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            self.refresh_table()
            return

        push_deleted_student(student)

        QMessageBox.information(
            self,
            "Deleted",
            (
                f"Student '{student.name}' has been soft-deleted successfully. "
                "The record is retained and can be restored."
            ),
        )
        log_student_deleted(student)
        notification_service.notify_student_deleted(student)
        self.refresh_table()
        self._update_undo_button_state()

    def _handle_restore(self):
        student_db_id = self._get_selected_database_id()
        if student_db_id is None:
            show_validation_error(
                self,
                "Please select a deleted student row to restore.",
            )
            return

        try:
            restored = restore_student(student_db_id)
        except AppError as error:
            handle_app_exception(self, error)
            self.refresh_table()
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            self.refresh_table()
            return

        QMessageBox.information(
            self,
            "Restored",
            (
                f"Student '{restored.name}' ({restored.student_id}) "
                "has been restored successfully."
            ),
        )
        self.refresh_table()

    def _handle_undo(self):
        if not can_undo_delete():
            show_validation_error(self, "No deleted student is available to undo.")
            return

        try:
            restored = undo_last_deleted_student()
        except ValidationError as error:
            show_validation_error(self, error.message)
            return
        except DuplicateStudentError as error:
            handle_duplicate_student_error(self, error)
            self._update_undo_button_state()
            return
        except sqlite3.IntegrityError:
            show_validation_error(
                self,
                "Unable to restore the deleted student because that Student ID already exists.",
            )
            self._update_undo_button_state()
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._update_undo_button_state()
            return

        QMessageBox.information(
            self,
            "Undo Successful",
            (
                f"Student '{restored.name}' ({restored.student_id}) "
                "has been restored successfully."
            ),
        )
        self.refresh_table()
        self._update_undo_button_state()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
