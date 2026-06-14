"""
Theme settings screen.

Phase 30: Switch between light and dark mode using persistent theme settings.
"""

from PySide2.QtWidgets import (
    QApplication,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.ui_styles import (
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
from services.theme_service import (
    get_current_mode,
    is_dark_mode,
    load_theme_settings,
    theme_settings,
)


class ThemeSettingsWindow(QWidget):
    """Screen for selecting and applying light or dark theme mode."""

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._refresh_status()

    def _setup_window(self):
        configure_window(
            self,
            "Theme Settings - Student Management System",
            min_width=640,
            min_height=420,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Theme Settings")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Switch between light and dark mode with persistent Qt StyleSheets"
        )
        style_subtitle_label(self.subtitle_label)

        self.status_label = QLabel("")
        style_summary_label(self.status_label)

        self.light_mode_button = QPushButton("Light Mode")
        self.dark_mode_button = QPushButton("Dark Mode")
        style_primary_button(self.light_mode_button)
        style_secondary_button(self.dark_mode_button)

        action_layout = create_button_row(
            self.light_mode_button,
            self.dark_mode_button,
        )

        info_group = QGroupBox("Theme Architecture")
        info_text = QLabel(
            "theme_settings stores the active mode in memory and in "
            "data/settings/theme_settings.json. THEME_PRESETS provides "
            "mode-specific StyleSheet fragments applied globally through "
            "QApplication.setStyleSheet()."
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
        main_layout.addWidget(self.status_label)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.light_mode_button.clicked.connect(self._apply_light_mode)
        self.dark_mode_button.clicked.connect(self._apply_dark_mode)

    def _refresh_status(self):
        load_theme_settings()
        mode = get_current_mode().title()
        self.status_label.setText(
            f"Current Theme: {mode} Mode\n"
            f"Stored Settings: {theme_settings}\n"
            "Theme preference is saved automatically and restored on app startup."
        )

        if is_dark_mode():
            style_secondary_button(self.light_mode_button)
            style_primary_button(self.dark_mode_button)
        else:
            style_primary_button(self.light_mode_button)
            style_secondary_button(self.dark_mode_button)

    def _apply_theme(self, mode):
        from services.theme_service import apply_theme

        app = QApplication.instance()
        if app is None:
            return

        apply_theme(app, mode)
        self._refresh_status()

        QMessageBox.information(
            self,
            "Theme Updated",
            (
                f"{mode.title()} mode has been applied and saved.\n\n"
                "Reopen screens to refresh widget-specific styles where needed."
            ),
        )

    def _apply_light_mode(self):
        self._apply_theme("light")

    def _apply_dark_mode(self):
        self._apply_theme("dark")

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
