"""
Student photos screen.

Phase 26: Upload, change, and preview student photos using QFileDialog.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtGui import QPixmap
from PySide2.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import (
    handle_database_exception,
    show_validation_error,
)
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_form_grid,
    configure_window,
    restore_window,
    create_toolbar_row,
    style_field_label,
    style_form_control,
    style_info_label,
    style_line_edit,
    style_preview_box,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_title_label,
)
from exceptions import DatabaseError
from services.photo_service import (
    FILE_DIALOG_FILTER,
    change_photo,
    get_photo_path,
    has_photo,
    upload_photo,
)
from services.student_service import get_all_students


class StudentPhotosWindow(QWidget):
    """Screen for managing and previewing student profile photos."""

    PREVIEW_SIZE = 240

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._students = []
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_students()

    def _setup_window(self):
        configure_window(
            self,
            "Student Photos - Student Management System",
            min_width=760,
            min_height=620,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Student Photos")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Upload, change, and preview student photos with fast dictionary cache lookup"
        )
        style_subtitle_label(self.subtitle_label)

        self.student_label = QLabel("Student")
        style_field_label(self.student_label)
        self.student_combo = QComboBox()
        style_form_control(self.student_combo)

        self.photo_status_label = QLabel("Photo Status: No photo uploaded")
        style_info_label(self.photo_status_label)

        selection_layout = QGridLayout()
        configure_form_grid(selection_layout)
        selection_layout.addWidget(self.student_label, 0, 0)
        selection_layout.addWidget(self.student_combo, 0, 1)
        selection_layout.addWidget(self.photo_status_label, 1, 1)

        preview_group = QGroupBox("Photo Preview")
        self.preview_label = QLabel("No photo selected")
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumSize(self.PREVIEW_SIZE, self.PREVIEW_SIZE)
        self.preview_label.setFrameShape(QFrame.Box)
        style_preview_box(self.preview_label)

        preview_layout = QVBoxLayout()
        preview_layout.addWidget(self.preview_label, alignment=Qt.AlignCenter)
        preview_group.setLayout(preview_layout)

        self.upload_button = QPushButton("Upload Photo")
        self.change_button = QPushButton("Change Photo")
        self.refresh_button = QPushButton("Refresh Preview")
        style_primary_button(self.upload_button)
        style_secondary_button(self.change_button)
        style_secondary_button(self.refresh_button)

        action_layout = create_toolbar_row(
            [self.upload_button, self.change_button],
            [self.refresh_button],
        )

        info_group = QGroupBox("Storage Strategy")
        info_text = QLabel(
            "Photos are copied into data/student_photos/ and mapped to students "
            "in SQLite. The photo_cache dictionary stores student_db_id -> file path "
            "for O(1) preview lookup without repeated database reads."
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
        main_layout.addLayout(selection_layout)
        main_layout.addWidget(preview_group)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.student_combo.currentIndexChanged.connect(self._handle_student_changed)
        self.upload_button.clicked.connect(self._handle_upload_photo)
        self.change_button.clicked.connect(self._handle_change_photo)
        self.refresh_button.clicked.connect(self._refresh_preview)

    def _load_students(self):
        try:
            self._students = get_all_students()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._students = []

        self.student_combo.blockSignals(True)
        self.student_combo.clear()
        for student in self._students:
            self.student_combo.addItem(
                f"{student.student_id} - {student.name}",
                student.id,
            )
        self.student_combo.blockSignals(False)

        if self._students:
            self._handle_student_changed()
        else:
            self._set_photo_controls_enabled(False)
            self._show_preview_placeholder("No students available")

    def _get_selected_student_db_id(self):
        student_db_id = self.student_combo.currentData()
        if student_db_id is None:
            return None
        return int(student_db_id)

    def _set_photo_controls_enabled(self, has_students):
        self.upload_button.setEnabled(has_students)
        self.change_button.setEnabled(has_students)
        self.refresh_button.setEnabled(has_students)

    def _update_photo_status(self, student_db_id):
        if student_db_id is None:
            self.photo_status_label.setText("Photo Status: No student selected")
            self.upload_button.setEnabled(False)
            self.change_button.setEnabled(False)
            return

        if has_photo(student_db_id):
            self.photo_status_label.setText("Photo Status: Photo uploaded")
            self.upload_button.setEnabled(False)
            self.change_button.setEnabled(True)
        else:
            self.photo_status_label.setText("Photo Status: No photo uploaded")
            self.upload_button.setEnabled(True)
            self.change_button.setEnabled(False)

    def _show_preview_placeholder(self, message):
        self.preview_label.setPixmap(QPixmap())
        self.preview_label.setText(message)

    def _refresh_preview(self):
        student_db_id = self._get_selected_student_db_id()
        if student_db_id is None:
            self._show_preview_placeholder("Select a student to preview a photo")
            return

        try:
            photo_path = get_photo_path(student_db_id)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._show_preview_placeholder("Unable to load photo preview")
            return

        if not photo_path:
            self._show_preview_placeholder("No photo uploaded for this student")
            self._update_photo_status(student_db_id)
            return

        pixmap = QPixmap(photo_path)
        if pixmap.isNull():
            self._show_preview_placeholder("Unable to preview the stored photo file")
            return

        scaled_pixmap = pixmap.scaled(
            self.PREVIEW_SIZE,
            self.PREVIEW_SIZE,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.preview_label.setText("")
        self.preview_label.setPixmap(scaled_pixmap)
        self._update_photo_status(student_db_id)

    def _handle_student_changed(self):
        if not self._students:
            return
        self._refresh_preview()

    def _select_photo_file(self, dialog_title):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            dialog_title,
            "",
            FILE_DIALOG_FILTER,
        )
        return file_path.strip() if file_path else ""

    def _handle_upload_photo(self):
        student_db_id = self._get_selected_student_db_id()
        if student_db_id is None:
            show_validation_error(self, "Please select a student first.")
            return

        source_path = self._select_photo_file("Upload Student Photo")
        if not source_path:
            return

        try:
            upload_photo(student_db_id, source_path)
        except ValueError as error:
            show_validation_error(self, str(error))
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(
            self,
            "Photo Uploaded",
            "The student photo has been uploaded successfully.",
        )
        self._refresh_preview()

    def _handle_change_photo(self):
        student_db_id = self._get_selected_student_db_id()
        if student_db_id is None:
            show_validation_error(self, "Please select a student first.")
            return

        source_path = self._select_photo_file("Change Student Photo")
        if not source_path:
            return

        try:
            change_photo(student_db_id, source_path)
        except ValueError as error:
            show_validation_error(self, str(error))
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        QMessageBox.information(
            self,
            "Photo Updated",
            "The student photo has been changed successfully.",
        )
        self._refresh_preview()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
