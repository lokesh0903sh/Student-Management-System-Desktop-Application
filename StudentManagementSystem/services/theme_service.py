"""
Theme service layer.

Phase 30: Light and dark theme management using Qt StyleSheets.
Phase 32: Theme persistence is managed by ConfigService via config.json.
"""

import json
import os

from database.db import BASE_DIR

SETTINGS_DIR = os.path.join(BASE_DIR, "data", "settings")
THEME_SETTINGS_FILE = os.path.join(SETTINGS_DIR, "theme_settings.json")

THEME_MODES = ("light", "dark")
DEFAULT_THEME_MODE = "light"

# Runtime theme settings dictionary
theme_settings = {
    "mode": DEFAULT_THEME_MODE,
}

LIGHT_THEME = {
    "mode": "light",
    "title": "font-size: 26px; font-weight: 700; color: #0f172a;",
    "subtitle": "font-size: 13px; color: #64748b;",
    "field_label": "font-size: 13px; font-weight: 600; color: #334155;",
    "stat_card": (
        "font-size: 15px; font-weight: 600; padding: 18px 20px; "
        "background-color: #ffffff; color: #0f172a; "
        "border: 1px solid #dbe3ef; border-left: 4px solid #2563eb; "
        "border-radius: 10px;"
    ),
    "summary_card": (
        "padding: 14px 16px; background-color: #ffffff; "
        "border: 1px solid #dbe3ef; border-radius: 10px; color: #334155;"
    ),
    "panel_frame": (
        "QFrame#panelFrame {"
        "  background-color: #ffffff;"
        "  border: 1px solid #dbe3ef;"
        "  border-radius: 12px;"
        "}"
    ),
    "login_card": (
        "QFrame#loginCard {"
        "  background-color: #ffffff;"
        "  border: 1px solid #dbe3ef;"
        "  border-radius: 14px;"
        "}"
    ),
    "page_header": (
        "font-size: 12px; font-weight: 600; color: #64748b; "
        "padding: 8px 0 4px 0;"
    ),
    "info_label": "color: #495057; font-style: italic;",
    "lookup_success": "color: #2563eb; font-style: italic;",
    "lookup_error": "color: #dc2626; font-style: italic;",
    "readonly_input": (
        "background-color: #e9ecef; color: #495057; "
        "border: 1px solid #ced4da; border-radius: 4px; padding: 6px;"
    ),
    "line_edit": (
        "padding: 8px; border: 1px solid #ced4da; border-radius: 4px; "
        "background-color: #ffffff; color: #1a1a2e;"
    ),
    "primary_button": (
        "QPushButton {"
        "  background-color: #2563eb; color: white; border: none;"
        "  border-radius: 6px; padding: 10px 18px; font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #1d4ed8; }"
        "QPushButton:pressed { background-color: #1e40af; }"
    ),
    "secondary_button": (
        "QPushButton {"
        "  background-color: #ffffff; color: #1a1a2e;"
        "  border: 1px solid #ced4da; border-radius: 6px; padding: 10px 18px;"
        "  font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #f8f9fa; }"
    ),
    "danger_button": (
        "QPushButton {"
        "  background-color: #dc2626; color: white; border: none;"
        "  border-radius: 6px; padding: 10px 18px; font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #b91c1c; }"
    ),
    "table": (
        "QTableWidget {"
        "  gridline-color: #e2e8f0;"
        "  background-color: #ffffff;"
        "  alternate-background-color: #f8fafc;"
        "  color: #0f172a;"
        "  border: 1px solid #dbe3ef;"
        "  border-radius: 10px;"
        "  selection-background-color: #dbeafe;"
        "  selection-color: #0f172a;"
        "}"
        "QHeaderView::section {"
        "  background-color: #334155;"
        "  padding: 11px 12px;"
        "  border: none;"
        "  border-right: 1px solid #475569;"
        "  border-bottom: 1px solid #475569;"
        "  font-weight: 600;"
        "  color: #ffffff;"
        "}"
    ),
    "preview_box": (
        "QLabel {"
        "  background-color: #f8f9fa;"
        "  border: 1px solid #dee2e6;"
        "  border-radius: 6px;"
        "  color: #6c757d;"
        "}"
    ),
    "global": (
        "QWidget { background-color: #eef2f7; color: #0f172a; }"
        "QGroupBox {"
        "  background-color: #ffffff;"
        "  color: #0f172a;"
        "  border: 1px solid #dbe3ef;"
        "  border-radius: 12px;"
        "  margin-top: 18px;"
        "  padding: 18px;"
        "  padding-top: 28px;"
        "  font-weight: 600;"
        "}"
        "QGroupBox::title {"
        "  subcontrol-origin: margin;"
        "  left: 14px;"
        "  padding: 0 8px;"
        "  color: #334155;"
        "}"
        "QComboBox, QDateEdit, QSpinBox {"
        "  padding: 8px 10px;"
        "  border: 1px solid #cbd5e1;"
        "  border-radius: 8px;"
        "  background-color: #ffffff;"
        "  color: #0f172a;"
        "  min-height: 20px;"
        "}"
        "QComboBox:focus, QDateEdit:focus, QSpinBox:focus {"
        "  border: 1px solid #2563eb;"
        "}"
        "QComboBox::drop-down {"
        "  border: none;"
        "  width: 24px;"
        "}"
        "QCheckBox { spacing: 8px; color: #334155; }"
        "QFrame { background-color: transparent; color: #0f172a; }"
        "QScrollBar:vertical {"
        "  background: #f1f5f9;"
        "  width: 10px;"
        "  border-radius: 5px;"
        "}"
        "QScrollBar::handle:vertical {"
        "  background: #cbd5e1;"
        "  border-radius: 5px;"
        "  min-height: 24px;"
        "}"
        "QScrollBar::handle:vertical:hover { background: #94a3b8; }"
        "QScrollBar:horizontal {"
        "  background: #f1f5f9;"
        "  height: 10px;"
        "  border-radius: 5px;"
        "}"
        "QScrollBar::handle:horizontal {"
        "  background: #cbd5e1;"
        "  border-radius: 5px;"
        "  min-width: 24px;"
        "}"
    ),
}

DARK_THEME = {
    "mode": "dark",
    "title": "font-size: 26px; font-weight: 700; color: #f8fafc;",
    "subtitle": "font-size: 13px; color: #94a3b8;",
    "field_label": "font-size: 13px; font-weight: 600; color: #cbd5e1;",
    "stat_card": (
        "font-size: 15px; font-weight: 600; padding: 18px 20px; "
        "background-color: #1e293b; color: #f8fafc; "
        "border: 1px solid #334155; border-left: 4px solid #3b82f6; "
        "border-radius: 10px;"
    ),
    "summary_card": (
        "padding: 14px 16px; background-color: #1e293b; "
        "border: 1px solid #334155; border-radius: 10px; color: #e2e8f0;"
    ),
    "panel_frame": (
        "QFrame#panelFrame {"
        "  background-color: #1e293b;"
        "  border: 1px solid #334155;"
        "  border-radius: 12px;"
        "}"
    ),
    "login_card": (
        "QFrame#loginCard {"
        "  background-color: #1e293b;"
        "  border: 1px solid #334155;"
        "  border-radius: 14px;"
        "}"
    ),
    "page_header": (
        "font-size: 12px; font-weight: 600; color: #94a3b8; "
        "padding: 8px 0 4px 0;"
    ),
    "info_label": "color: #9ca3af; font-style: italic;",
    "lookup_success": "color: #60a5fa; font-style: italic;",
    "lookup_error": "color: #f87171; font-style: italic;",
    "readonly_input": (
        "background-color: #374151; color: #e5e7eb; "
        "border: 1px solid #4b5563; border-radius: 4px; padding: 6px;"
    ),
    "line_edit": (
        "padding: 8px; border: 1px solid #4b5563; border-radius: 4px; "
        "background-color: #111827; color: #f3f4f6;"
    ),
    "primary_button": (
        "QPushButton {"
        "  background-color: #2563eb; color: white; border: none;"
        "  border-radius: 6px; padding: 10px 18px; font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #1d4ed8; }"
        "QPushButton:pressed { background-color: #1e40af; }"
    ),
    "secondary_button": (
        "QPushButton {"
        "  background-color: #1f2937; color: #f3f4f6;"
        "  border: 1px solid #4b5563; border-radius: 6px; padding: 10px 18px;"
        "  font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #374151; }"
    ),
    "danger_button": (
        "QPushButton {"
        "  background-color: #dc2626; color: white; border: none;"
        "  border-radius: 6px; padding: 10px 18px; font-weight: 600;"
        "}"
        "QPushButton:hover { background-color: #b91c1c; }"
    ),
    "table": (
        "QTableWidget {"
        "  gridline-color: #334155;"
        "  background-color: #0f172a;"
        "  alternate-background-color: #1e293b;"
        "  color: #f8fafc;"
        "  border: 1px solid #334155;"
        "  border-radius: 10px;"
        "  selection-background-color: #1d4ed8;"
        "  selection-color: #ffffff;"
        "}"
        "QHeaderView::section {"
        "  background-color: #1e293b;"
        "  padding: 11px 12px;"
        "  border: none;"
        "  border-right: 1px solid #334155;"
        "  border-bottom: 1px solid #475569;"
        "  font-weight: 600;"
        "  color: #f8fafc;"
        "}"
    ),
    "preview_box": (
        "QLabel {"
        "  background-color: #1f2937;"
        "  border: 1px solid #374151;"
        "  border-radius: 6px;"
        "  color: #9ca3af;"
        "}"
    ),
    "global": (
        "QWidget { background-color: #0b1220; color: #f8fafc; }"
        "QGroupBox {"
        "  background-color: #1e293b;"
        "  color: #f8fafc;"
        "  border: 1px solid #334155;"
        "  border-radius: 12px;"
        "  margin-top: 18px;"
        "  padding: 18px;"
        "  padding-top: 28px;"
        "  font-weight: 600;"
        "}"
        "QGroupBox::title {"
        "  subcontrol-origin: margin;"
        "  left: 14px;"
        "  padding: 0 8px;"
        "  color: #cbd5e1;"
        "}"
        "QComboBox, QDateEdit, QSpinBox {"
        "  padding: 8px 10px;"
        "  border: 1px solid #475569;"
        "  border-radius: 8px;"
        "  background-color: #0f172a;"
        "  color: #f8fafc;"
        "  min-height: 20px;"
        "}"
        "QComboBox:focus, QDateEdit:focus, QSpinBox:focus {"
        "  border: 1px solid #3b82f6;"
        "}"
        "QComboBox::drop-down {"
        "  border: none;"
        "  width: 24px;"
        "}"
        "QCheckBox { spacing: 8px; color: #cbd5e1; }"
        "QFrame { background-color: transparent; color: #f8fafc; }"
        "QScrollBar:vertical {"
        "  background: #1e293b;"
        "  width: 10px;"
        "  border-radius: 5px;"
        "}"
        "QScrollBar::handle:vertical {"
        "  background: #475569;"
        "  border-radius: 5px;"
        "  min-height: 24px;"
        "}"
        "QScrollBar::handle:vertical:hover { background: #64748b; }"
        "QScrollBar:horizontal {"
        "  background: #1e293b;"
        "  height: 10px;"
        "  border-radius: 5px;"
        "}"
        "QScrollBar::handle:horizontal {"
        "  background: #475569;"
        "  border-radius: 5px;"
        "  min-width: 24px;"
        "}"
    ),
}

THEME_PRESETS = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
}


def _ensure_settings_dir():
    os.makedirs(SETTINGS_DIR, exist_ok=True)


def load_theme_settings():
    """
    Load persistent theme settings from disk into theme_settings.

    Returns:
        The updated theme_settings dictionary.
    """
    from services.settings_service import load_app_settings, sync_theme_settings

    load_app_settings()
    sync_theme_settings()
    return theme_settings


def save_theme_settings():
    """Persist the in-memory theme_settings dictionary to disk."""
    from services.settings_service import app_settings, save_app_settings

    app_settings["theme"] = theme_settings.get("mode", DEFAULT_THEME_MODE)
    save_app_settings()
    return theme_settings


def get_current_mode():
    """Return the active theme mode from theme_settings."""
    mode = theme_settings.get("mode", DEFAULT_THEME_MODE)
    if mode not in THEME_MODES:
        return DEFAULT_THEME_MODE
    return mode


def get_active_theme():
    """Return the full stylesheet dictionary for the active theme mode."""
    return THEME_PRESETS[get_current_mode()]


def get_style(style_key):
    """Return one Qt StyleSheet fragment from the active theme preset."""
    theme = get_active_theme()
    return theme.get(style_key, "")


def get_global_stylesheet(mode=None):
    """Return the application-wide stylesheet for the requested theme mode."""
    selected_mode = mode or get_current_mode()
    return THEME_PRESETS[selected_mode]["global"]


def set_theme_mode(mode):
    """
    Update theme_settings and persist the selected theme mode.

    Args:
        mode: Either 'light' or 'dark'.
    """
    if mode not in THEME_MODES:
        raise ValueError("Theme mode must be 'light' or 'dark'.")

    from services.settings_service import set_theme_mode as save_theme_setting

    theme_settings["mode"] = mode
    save_theme_setting(mode)
    return theme_settings


def apply_theme(app, mode=None):
    """
    Apply the selected theme to the Qt application.

    Theme architecture:
    1. theme_settings stores the active mode
    2. THEME_PRESETS provides mode-specific StyleSheet fragments
    3. QApplication.setStyleSheet applies the global theme layer
    """
    if mode is not None:
        set_theme_mode(mode)

    app.setStyleSheet(get_global_stylesheet(get_current_mode()))
    return theme_settings


def is_dark_mode():
    """Return True when dark mode is active."""
    return get_current_mode() == "dark"
