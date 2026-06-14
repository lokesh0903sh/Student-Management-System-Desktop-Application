"""
Course management screen.

Phase 18: Manage courses and assign courses to students.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QComboBox,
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

from models.course import Course
from screens.error_handler import (
    handle_app_exception,
    handle_database_exception,
    show_operation_failed,
    show_validation_error,
)
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_form_grid,
    configure_window,
    restore_window,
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
    style_table,
    style_title_label,
)
from services.attendance_service import lookup_student, refresh_student_cache
from services.course_service import (
    add_course,
    assign_course_to_student,
    delete_course,
    get_all_courses,
    get_students_for_course,
    refresh_course_students,
    update_course,
)
from exceptions import AppError, DatabaseError


class CourseWindow(QWidget):
    """Screen for course CRUD and student assignment."""

    COURSE_HEADERS = ["ID", "Course Code", "Course Name", "Description"]
    STUDENT_HEADERS = ["Student ID", "Name", "Email", "Phone"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._selected_course_id = None
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._initialize_data()

    def _setup_window(self):
        configure_window(
            self,
            "Courses - Student Management System",
            min_width=980,
            min_height=680,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Course Management")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Manage courses and map students using an in-memory course_students dictionary"
        )
        style_subtitle_label(self.subtitle_label)

        course_group = QGroupBox("Course Details")
        self.code_label = QLabel("Course Code")
        style_field_label(self.code_label)
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("e.g. BCA")
        style_line_edit(self.code_input)

        self.name_label = QLabel("Course Name")
        style_field_label(self.name_label)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Bachelor of Computer Applications")
        style_line_edit(self.name_input)

        self.description_label = QLabel("Description")
        style_field_label(self.description_label)
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Optional course description")
        style_line_edit(self.description_input)

        course_grid = QGridLayout()
        configure_form_grid(course_grid)
        course_grid.addWidget(self.code_label, 0, 0, Qt.AlignRight)
        course_grid.addWidget(self.code_input, 0, 1)
        course_grid.addWidget(self.name_label, 1, 0, Qt.AlignRight)
        course_grid.addWidget(self.name_input, 1, 1)
        course_grid.addWidget(self.description_label, 2, 0, Qt.AlignRight)
        course_grid.addWidget(self.description_input, 2, 1)

        self.add_button = QPushButton("Add Course")
        self.update_button = QPushButton("Edit Course")
        self.delete_button = QPushButton("Delete Course")
        self.clear_button = QPushButton("Clear")
        self.refresh_button = QPushButton("Refresh")
        style_primary_button(self.add_button)
        style_secondary_button(self.update_button)
        style_danger_button(self.delete_button)
        style_secondary_button(self.clear_button)
        style_secondary_button(self.refresh_button)

        course_buttons = create_button_row(
            self.add_button,
            self.update_button,
            self.delete_button,
            self.clear_button,
            self.refresh_button,
        )

        course_layout = QVBoxLayout()
        course_layout.addLayout(course_grid)
        course_layout.addLayout(course_buttons)
        course_group.setLayout(course_layout)

        assign_group = QGroupBox("Assign Course To Student")
        self.assign_student_label = QLabel("Student ID")
        style_field_label(self.assign_student_label)
        self.assign_student_input = QLineEdit()
        self.assign_student_input.setPlaceholderText("Enter Student ID")
        style_line_edit(self.assign_student_input)

        self.assign_lookup_label = QLabel("Student: —")
        style_info_label(self.assign_lookup_label)

        self.assign_course_label = QLabel("Course")
        style_field_label(self.assign_course_label)
        self.assign_course_combo = QComboBox()
        style_form_control(self.assign_course_combo)

        self.assign_button = QPushButton("Assign Course")
        style_primary_button(self.assign_button)

        assign_grid = QGridLayout()
        configure_form_grid(assign_grid)
        assign_grid.addWidget(self.assign_student_label, 0, 0, Qt.AlignRight)
        assign_grid.addWidget(self.assign_student_input, 0, 1)
        assign_grid.addWidget(self.assign_lookup_label, 1, 1)
        assign_grid.addWidget(self.assign_course_label, 2, 0, Qt.AlignRight)
        assign_grid.addWidget(self.assign_course_combo, 2, 1)

        assign_buttons = create_button_row(self.assign_button)

        assign_layout = QVBoxLayout()
        assign_layout.addLayout(assign_grid)
        assign_layout.addLayout(assign_buttons)
        assign_group.setLayout(assign_layout)

        self.courses_table = QTableWidget()
        self._configure_table(self.courses_table, self.COURSE_HEADERS)

        self.students_table = QTableWidget()
        self._configure_table(self.students_table, self.STUDENT_HEADERS)

        tables_layout = QHBoxLayout()
        tables_layout.setSpacing(BUTTON_SPACING)
        tables_layout.addWidget(self.courses_table, stretch=1)
        tables_layout.addWidget(self.students_table, stretch=1)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(course_group)
        main_layout.addWidget(assign_group)
        main_layout.addLayout(tables_layout, stretch=1)

        self.setLayout(main_layout)

    def _configure_table(self, table, headers):
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        stretch_column = 2 if len(headers) > 2 else None
        configure_content_table(table, stretch_column=stretch_column)

    def _connect_signals(self):
        self.assign_student_input.textChanged.connect(self._update_assign_lookup)
        self.add_button.clicked.connect(self._handle_add)
        self.update_button.clicked.connect(self._handle_update)
        self.delete_button.clicked.connect(self._handle_delete)
        self.clear_button.clicked.connect(self._handle_clear)
        self.refresh_button.clicked.connect(self._load_data)
        self.assign_button.clicked.connect(self._handle_assign)
        self.courses_table.itemSelectionChanged.connect(self._load_selected_course)
        self.courses_table.itemSelectionChanged.connect(self._load_course_students)

    def _initialize_data(self):
        try:
            refresh_student_cache()
            self._load_data()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)

    def _load_data(self):
        try:
            refresh_course_students()
            courses = get_all_courses()
            self._populate_courses_table(courses)
            self._reload_course_combo(courses)
            self._load_course_students()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)

    def _reload_course_combo(self, courses):
        self.assign_course_combo.clear()
        for course in courses:
            self.assign_course_combo.addItem(
                f"{course.course_code} - {course.course_name}",
                course.course_code,
            )

    def _populate_courses_table(self, courses):
        self.courses_table.setRowCount(len(courses))
        for row_index, course in enumerate(courses):
            values = [
                str(course.id),
                course.course_code,
                course.course_name,
                course.description,
            ]
            for column_index, value in enumerate(values):
                self.courses_table.setItem(
                    row_index, column_index, QTableWidgetItem(value)
                )
        self.courses_table.resizeColumnsToContents()

    def _populate_students_table(self, students):
        self.students_table.setRowCount(len(students))
        for row_index, student in enumerate(students):
            values = [
                student.student_id,
                student.name,
                student.email,
                student.phone,
            ]
            for column_index, value in enumerate(values):
                self.students_table.setItem(
                    row_index, column_index, QTableWidgetItem(value)
                )
        self.students_table.resizeColumnsToContents()

    def _load_selected_course(self):
        row = self.courses_table.currentRow()
        if row < 0:
            return

        self._selected_course_id = int(self.courses_table.item(row, 0).text())
        self.code_input.setText(self.courses_table.item(row, 1).text())
        self.name_input.setText(self.courses_table.item(row, 2).text())
        self.description_input.setText(self.courses_table.item(row, 3).text())

        course_code = self.courses_table.item(row, 1).text()
        index = self.assign_course_combo.findData(course_code)
        if index >= 0:
            self.assign_course_combo.setCurrentIndex(index)

    def _load_course_students(self):
        row = self.courses_table.currentRow()
        if row < 0:
            self.students_table.setRowCount(0)
            return

        course_code = self.courses_table.item(row, 1).text()
        students = get_students_for_course(course_code)
        self._populate_students_table(students)

    def _update_assign_lookup(self):
        student_id = self.assign_student_input.text().strip()
        if not student_id:
            self.assign_lookup_label.setText("Student: —")
            return

        student = lookup_student(student_id)
        if student is None:
            self.assign_lookup_label.setText(f"Student: Not found for ID '{student_id}'")
            style_lookup_error(self.assign_lookup_label)
            return

        self.assign_lookup_label.setText(
            f"Student: {student.name} | Current Course: {student.course or 'None'}"
        )
        style_lookup_success(self.assign_lookup_label)

    def _validate_course_form(self):
        course_code = self.code_input.text().strip()
        course_name = self.name_input.text().strip()

        if not course_code:
            return False, "Course code is required."
        if not course_name:
            return False, "Course name is required."
        return True, None

    def _handle_add(self):
        is_valid, message = self._validate_course_form()
        if not is_valid:
            show_validation_error(self, message)
            return

        course = Course(
            course_code=self.code_input.text().strip(),
            course_name=self.name_input.text().strip(),
            description=self.description_input.text().strip(),
        )

        try:
            add_course(course)
        except sqlite3.IntegrityError:
            show_validation_error(
                self,
                f"Course code '{course.course_code}' already exists.",
            )
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(self, "Success", "Course added successfully.")
        self._handle_clear()
        self._load_data()

    def _handle_update(self):
        if self._selected_course_id is None:
            show_validation_error(self, "Please select a course to edit.")
            return

        is_valid, message = self._validate_course_form()
        if not is_valid:
            show_validation_error(self, message)
            return

        course = Course(
            id=self._selected_course_id,
            course_code=self.code_input.text().strip(),
            course_name=self.name_input.text().strip(),
            description=self.description_input.text().strip(),
        )

        try:
            updated = update_course(course)
        except sqlite3.IntegrityError:
            show_validation_error(
                self,
                f"Course code '{course.course_code}' already exists.",
            )
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        if not updated:
            show_operation_failed(self, "Update Failed", "Course record not found.")
            self._load_data()
            return

        QMessageBox.information(self, "Success", "Course updated successfully.")
        self._handle_clear()
        self._load_data()

    def _handle_delete(self):
        if self._selected_course_id is None:
            show_validation_error(self, "Please select a course to delete.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete the selected course?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            delete_course(self._selected_course_id)
        except AppError as error:
            handle_app_exception(self, error)
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(self, "Deleted", "Course deleted successfully.")
        self._handle_clear()
        self._load_data()

    def _handle_assign(self):
        student_id = self.assign_student_input.text().strip()
        course_code = self.assign_course_combo.currentData()

        if not student_id:
            show_validation_error(self, "Please enter a Student ID.")
            return
        if not course_code:
            show_validation_error(self, "Please select a course to assign.")
            return

        try:
            student = assign_course_to_student(student_id, course_code)
        except AppError as error:
            handle_app_exception(self, error)
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(
            self,
            "Assigned",
            f"Student '{student.name}' assigned to course '{course_code}'.",
        )
        self.assign_student_input.clear()
        self._load_data()

    def _handle_clear(self):
        self._selected_course_id = None
        self.code_input.clear()
        self.name_input.clear()
        self.description_input.clear()
        self.courses_table.clearSelection()
        self.students_table.setRowCount(0)
        self.code_input.setFocus()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
