"""
Application settings screen.

Phase 32: Manage theme, export path, and backup location with persistent storage.
Phase 39: Settings loaded from ConfigService and data/config/config.json.
"""

from PySide2.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_form_grid,
    configure_window,
    restore_window,
    create_button_row,
    create_path_row,
    style_field_label,
    style_form_control,
    style_line_edit,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.config_service import CONFIG_FILE
from exceptions import SettingsError
from services.settings_service import (
    app_settings,
    get_app_settings,
    load_app_settings,
    update_app_settings,
)
from services.theme_service import apply_theme


class SettingsWindow(QWidget):
    """Screen for managing persistent application configuration."""

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_settings_into_form()

    def _setup_window(self):
        configure_window(
            self,
            "Settings - Student Management System",
            min_width=760,
            min_height=520,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Application Settings")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Manage theme, export path, backup path, and pagination size"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.theme_label = QLabel("Theme")
        style_field_label(self.theme_label)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Light", "Dark"])
        style_form_control(self.theme_combo)

        self.export_path_label = QLabel("Export Path")
        style_field_label(self.export_path_label)
        self.export_path_input = QLineEdit()
        self.export_browse_button = QPushButton("Browse")
        style_secondary_button(self.export_browse_button)

        self.backup_location_label = QLabel("Backup Location")
        style_field_label(self.backup_location_label)
        self.backup_location_input = QLineEdit()
        self.backup_browse_button = QPushButton("Browse")
        style_secondary_button(self.backup_browse_button)

        self.pagination_size_label = QLabel("Pagination Size")
        style_field_label(self.pagination_size_label)
        self.pagination_size_input = QSpinBox()
        self.pagination_size_input.setRange(5, 500)
        style_form_control(self.pagination_size_input)

        export_layout = create_path_row(
            self.export_path_input,
            self.export_browse_button,
        )
        backup_layout = create_path_row(
            self.backup_location_input,
            self.backup_browse_button,
        )

        form_grid = QGridLayout()
        configure_form_grid(form_grid)
        form_grid.addWidget(self.theme_label, 0, 0)
        form_grid.addWidget(self.theme_combo, 0, 1)
        form_grid.addWidget(self.export_path_label, 1, 0)
        form_grid.addLayout(export_layout, 1, 1)
        form_grid.addWidget(self.backup_location_label, 2, 0)
        form_grid.addLayout(backup_layout, 2, 1)
        form_grid.addWidget(self.pagination_size_label, 3, 0)
        form_grid.addWidget(self.pagination_size_input, 3, 1)

        self.save_button = QPushButton("Save Settings")
        style_primary_button(self.save_button)

        action_layout = create_button_row(self.save_button)

        info_group = QGroupBox("Configuration Management")
        info_text = QLabel(
            "All settings are stored centrally in config.json through ConfigService. "
            f"Active file: {CONFIG_FILE}"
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
        main_layout.addLayout(form_grid)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.export_browse_button.clicked.connect(self._browse_export_path)
        self.backup_browse_button.clicked.connect(self._browse_backup_location)
        self.save_button.clicked.connect(self._handle_save_settings)

    def _load_settings_into_form(self):
        load_app_settings()
        settings = get_app_settings()

        theme_index = 1 if settings["theme"] == "dark" else 0
        self.theme_combo.setCurrentIndex(theme_index)
        self.export_path_input.setText(settings["export_path"])
        self.backup_location_input.setText(settings["backup_location"])
        self.pagination_size_input.setValue(settings["pagination_size"])

        self.summary_label.setText(
            "Current configuration:\n"
            f"- Theme: {settings['theme'].title()}\n"
            f"- Export Path: {settings['export_path']}\n"
            f"- Backup Path: {settings['backup_location']}\n"
            f"- Pagination Size: {settings['pagination_size']}\n"
            f"- Config File: {CONFIG_FILE}\n"
            f"- Runtime Mirror: {app_settings}"
        )

    def _browse_export_path(self):
        selected = QFileDialog.getExistingDirectory(
            self,
            "Select Export Path",
            self.export_path_input.text().strip(),
        )
        if selected:
            self.export_path_input.setText(selected)

    def _browse_backup_location(self):
        selected = QFileDialog.getExistingDirectory(
            self,
            "Select Backup Location",
            self.backup_location_input.text().strip(),
        )
        if selected:
            self.backup_location_input.setText(selected)

    def _handle_save_settings(self):
        theme = "dark" if self.theme_combo.currentText().lower() == "dark" else "light"
        export_path = self.export_path_input.text().strip()
        backup_location = self.backup_location_input.text().strip()
        pagination_size = self.pagination_size_input.value()

        try:
            update_app_settings(
                theme=theme,
                export_path=export_path,
                backup_location=backup_location,
                pagination_size=pagination_size,
            )
        except SettingsError as error:
            QMessageBox.warning(self, "Settings Error", error.message)
            return

        app = QApplication.instance()
        if app is not None:
            apply_theme(app, theme)

        self._load_settings_into_form()

        QMessageBox.information(
            self,
            "Settings Saved",
            "Application settings were saved successfully and will be restored "
            "on the next app launch.",
        )

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
