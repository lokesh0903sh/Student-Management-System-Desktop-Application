"""
Add and edit student form screen.

Phase 8: Form to create new student records.
Phase 11: Edit existing student records with read-only Student ID.
Phase 13: Robust validation and database error handling.
Phase 14: Improved form layout, spacing, and alignment.
Phase 23: Duplicate student ID and email detection before save.
Phase 42: Validation handled by StudentValidator in the service layer.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpacerItem,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from models.student import Student
from screens.error_handler import (
    handle_app_exception,
    handle_database_exception,
    handle_duplicate_student_error,
    show_duplicate_student_error,
    show_operation_failed,
)
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_form_grid,
    configure_window,
    restore_window,
    create_toolbar_row,
    style_field_label,
    style_line_edit,
    style_primary_button,
    style_readonly_line_edit,
    style_secondary_button,
    style_subtitle_label,
    style_title_label,
)
from services.activity_log_service import log_student_added, log_student_updated
from services.notification_service import notification_service
from exceptions import AppError, DatabaseError, DuplicateStudentError, ValidationError
from services.student_service import add_student, update_student


class StudentFormWindow(QWidget):
    """Form for adding or editing a student record."""

    def __init__(self, dashboard=None, student_list=None, student=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._student_list = student_list
        self._editing_student = student
        self._is_edit_mode = student is not None
        self._setup_window()
        self._setup_ui()
        self._connect_signals()

        if self._is_edit_mode:
            self._configure_edit_mode()
            self._load_student_data(student)

    def _setup_window(self):
        title = "Edit Student" if self._is_edit_mode else "Add Student"
        configure_window(
            self,
            f"{title} - Student Management System",
            min_width=520,
            min_height=460,
        )

    def _setup_ui(self):
        form_title = "Edit Student" if self._is_edit_mode else "Add Student"
        self.title_label = QLabel(form_title)
        style_title_label(self.title_label)

        subtitle_text = (
            "Update the selected student details below."
            if self._is_edit_mode
            else "Enter student details below to create a new record."
        )
        self.subtitle_label = QLabel(subtitle_text)
        style_subtitle_label(self.subtitle_label)

        self.student_id_label = QLabel("Student ID")
        style_field_label(self.student_id_label)
        self.student_id_input = QLineEdit()
        self.student_id_input.setPlaceholderText("e.g. STU001")
        style_line_edit(self.student_id_input)

        self.name_label = QLabel("Name")
        style_field_label(self.name_label)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter full name")
        style_line_edit(self.name_input)

        self.email_label = QLabel("Email")
        style_field_label(self.email_label)
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("e.g. student@example.com")
        style_line_edit(self.email_input)

        self.phone_label = QLabel("Phone")
        style_field_label(self.phone_label)
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("10-digit phone number")
        style_line_edit(self.phone_input)

        self.course_label = QLabel("Course")
        style_field_label(self.course_label)
        self.course_input = QLineEdit()
        self.course_input.setPlaceholderText("e.g. BCA, MCA")
        style_line_edit(self.course_input)

        self.save_button = QPushButton("Save")
        self.clear_button = QPushButton("Clear")
        style_primary_button(self.save_button)
        style_secondary_button(self.clear_button)

        form_layout = QGridLayout()
        configure_form_grid(form_layout)
        form_layout.addWidget(self.student_id_label, 0, 0, Qt.AlignRight)
        form_layout.addWidget(self.student_id_input, 0, 1)
        form_layout.addWidget(self.name_label, 1, 0, Qt.AlignRight)
        form_layout.addWidget(self.name_input, 1, 1)
        form_layout.addWidget(self.email_label, 2, 0, Qt.AlignRight)
        form_layout.addWidget(self.email_input, 2, 1)
        form_layout.addWidget(self.phone_label, 3, 0, Qt.AlignRight)
        form_layout.addWidget(self.phone_input, 3, 1)
        form_layout.addWidget(self.course_label, 4, 0, Qt.AlignRight)
        form_layout.addWidget(self.course_input, 4, 1)

        button_layout = create_toolbar_row(
            [],
            [self.clear_button, self.save_button],
        )

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def _configure_edit_mode(self):
        self.student_id_input.setReadOnly(True)
        style_readonly_line_edit(self.student_id_input)

    def _load_student_data(self, student):
        """Populate form fields with an existing student record."""
        self.student_id_input.setText(student.student_id)
        self.name_input.setText(student.name)
        self.email_input.setText(student.email)
        self.phone_input.setText(student.phone)
        self.course_input.setText(student.course)

    def _connect_signals(self):
        self.save_button.clicked.connect(self._handle_save)
        self.clear_button.clicked.connect(self._handle_clear)

    def _focus_validation_field(self, field_name):
        field_map = {
            "student_id": self.student_id_input,
            "name": self.name_input,
            "email": self.email_input,
            "phone": self.phone_input,
        }
        widget = field_map.get(field_name)
        if widget is not None:
            widget.setFocus()

    def _handle_save(self):
        student = Student(
            id=self._editing_student.id if self._is_edit_mode else None,
            student_id=self.student_id_input.text().strip(),
            name=self.name_input.text().strip(),
            email=self.email_input.text().strip(),
            phone=self.phone_input.text().strip(),
            course=self.course_input.text().strip(),
        )

        if self._is_edit_mode:
            self._save_edited_student(student)
            return

        self._save_new_student(student)

    def _save_new_student(self, student):
        try:
            add_student(student)
        except DuplicateStudentError as error:
            handle_duplicate_student_error(self, error)
            if error.field == "email":
                self.email_input.setFocus()
            else:
                self.student_id_input.setFocus()
            return
        except sqlite3.IntegrityError:
            show_duplicate_student_error(self, student.student_id)
            self.student_id_input.setFocus()
            return
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError):
                self._focus_validation_field(error.field)
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        log_student_added(student)
        notification_service.notify_student_added(student)

        QMessageBox.information(
            self,
            "Success",
            f"Student '{student.name}' has been saved successfully.",
        )
        self._handle_clear()

    def _save_edited_student(self, student):
        try:
            update_student(student)
        except DuplicateStudentError as error:
            handle_duplicate_student_error(self, error)
            if error.field == "email":
                self.email_input.setFocus()
            else:
                self.student_id_input.setFocus()
            return
        except AppError as error:
            handle_app_exception(self, error)
            if isinstance(error, ValidationError):
                self._focus_validation_field(error.field)
            return
        except sqlite3.Error as error:
            handle_database_exception(self, error)
            return

        self._editing_student = student
        log_student_updated(student)

        QMessageBox.information(
            self,
            "Success",
            f"Student '{student.name}' has been updated successfully.",
        )

        if self._student_list is not None:
            try:
                self._student_list.refresh_table()
            except (DatabaseError, sqlite3.Error) as error:
                handle_database_exception(self, error)
        self.close()

    def _handle_clear(self):
        if self._is_edit_mode:
            self._load_student_data(self._editing_student)
            self.name_input.setFocus()
            return

        self.student_id_input.clear()
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.course_input.clear()
        self.student_id_input.setFocus()

    def closeEvent(self, event):
        if self._student_list is not None:
            restore_window(self._student_list)
            try:
                self._student_list.refresh_table()
            except (DatabaseError, sqlite3.Error) as error:
                handle_database_exception(self, error)
        elif self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
