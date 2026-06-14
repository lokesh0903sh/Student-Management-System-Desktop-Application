"""
Shared UI styling and layout helpers.

Phase 14: Consistent spacing, alignment, and widget styling across all screens.
Phase 30: Theme-aware StyleSheets loaded from theme_service.
"""

from PySide2.QtCore import Qt, QTimer
from PySide2.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from services.theme_service import get_style

WINDOW_MARGINS = (28, 28, 28, 28)
LAYOUT_SPACING = 16
FORM_GRID_H_SPACING = 16
FORM_GRID_V_SPACING = 12
BUTTON_SPACING = 12
FORM_LABEL_MIN_WIDTH = 120
LOGIN_CARD_MAX_WIDTH = 440
FORM_INPUT_MIN_WIDTH = 240
FORM_INPUT_MAX_WIDTH = 480
FORM_PATH_MAX_WIDTH = 640
FORM_FILTER_INPUT_MAX_WIDTH = 280


def apply_window_layout(layout):
    """Apply standard outer margins and spacing to a main layout."""
    layout.setContentsMargins(*WINDOW_MARGINS)
    layout.setSpacing(LAYOUT_SPACING)


def style_title_label(label):
    label.setStyleSheet(get_style("title"))


def style_subtitle_label(label):
    label.setStyleSheet(get_style("subtitle"))


def style_field_label(label):
    label.setStyleSheet(get_style("field_label"))
    label.setMinimumWidth(FORM_LABEL_MIN_WIDTH)


def style_stat_card(label):
    label.setStyleSheet(get_style("stat_card"))
    label.setMinimumHeight(72)
    label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)


def style_summary_label(label):
    label.setStyleSheet(get_style("summary_card"))


def style_status_chip(label):
    """Compact status badge that should not stretch across the screen."""
    style_summary_label(label)
    label.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)


def style_info_label(label):
    label.setStyleSheet(get_style("info_label"))


def style_lookup_success(label):
    label.setStyleSheet(get_style("lookup_success"))


def style_lookup_error(label):
    label.setStyleSheet(get_style("lookup_error"))


def _apply_input_sizing(widget, minimum_width, maximum_width):
    widget.setMinimumHeight(38)
    widget.setMinimumWidth(minimum_width)
    widget.setMaximumWidth(maximum_width)
    widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)


def style_line_edit(line_edit):
    line_edit.setStyleSheet(get_style("line_edit"))
    _apply_input_sizing(line_edit, FORM_INPUT_MIN_WIDTH, FORM_INPUT_MAX_WIDTH)


def style_filter_line_edit(line_edit):
    """Shorter inputs used in multi-column search/filter rows."""
    line_edit.setStyleSheet(get_style("line_edit"))
    _apply_input_sizing(
        line_edit,
        FORM_INPUT_MIN_WIDTH,
        FORM_FILTER_INPUT_MAX_WIDTH,
    )


def style_path_line_edit(line_edit):
    """Wider inputs for filesystem paths in settings screens."""
    line_edit.setStyleSheet(get_style("line_edit"))
    _apply_input_sizing(line_edit, 360, FORM_PATH_MAX_WIDTH)


def style_readonly_line_edit(line_edit):
    line_edit.setStyleSheet(get_style("readonly_input"))
    _apply_input_sizing(line_edit, FORM_INPUT_MIN_WIDTH, FORM_INPUT_MAX_WIDTH)


def style_form_control(widget):
    """Apply consistent sizing to dropdowns, date pickers, and spin boxes."""
    _apply_input_sizing(widget, FORM_INPUT_MIN_WIDTH, FORM_INPUT_MAX_WIDTH)


def style_filter_control(widget):
    """Compact dropdowns used in filter/search toolbars."""
    _apply_input_sizing(
        widget,
        FORM_INPUT_MIN_WIDTH,
        FORM_FILTER_INPUT_MAX_WIDTH,
    )


def style_primary_button(button):
    button.setMinimumHeight(42)
    button.setMinimumWidth(110)
    button.setStyleSheet(get_style("primary_button"))


def style_secondary_button(button):
    button.setMinimumHeight(42)
    button.setMinimumWidth(110)
    button.setStyleSheet(get_style("secondary_button"))


def style_danger_button(button):
    button.setMinimumHeight(42)
    button.setMinimumWidth(110)
    button.setStyleSheet(get_style("danger_button"))


def configure_action_button(button):
    """Let dashboard action buttons expand evenly inside a grid layout."""
    button.setMinimumHeight(44)
    button.setMinimumWidth(96)
    button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


def configure_action_grid(grid_layout, columns=5):
    """Configure a multi-row action button grid for dashboard navigation."""
    grid_layout.setHorizontalSpacing(BUTTON_SPACING)
    grid_layout.setVerticalSpacing(BUTTON_SPACING)
    for column in range(columns):
        grid_layout.setColumnStretch(column, 1)


def style_table(table):
    table.setStyleSheet(get_style("table"))


def configure_content_table(table, stretch_column=None, stretch_last=False):
    """Apply table styling and sensible column sizing on wide screens."""
    style_table(table)
    table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    header = table.horizontalHeader()
    header.setStretchLastSection(stretch_last)
    if stretch_column is not None:
        header.setSectionResizeMode(stretch_column, QHeaderView.Stretch)


def style_preview_box(label):
    label.setStyleSheet(get_style("preview_box"))


def style_panel_frame(frame):
    """Style a card-like panel container."""
    frame.setObjectName("panelFrame")
    frame.setFrameShape(QFrame.NoFrame)
    frame.setStyleSheet(get_style("panel_frame"))


def style_login_card(frame):
    """Style the centered login card."""
    frame.setObjectName("loginCard")
    frame.setFrameShape(QFrame.NoFrame)
    frame.setStyleSheet(get_style("login_card"))
    frame.setMaximumWidth(LOGIN_CARD_MAX_WIDTH)


def configure_form_grid(grid_layout):
    """
    Align labels in column 0, inputs in column 1, and absorb extra width in column 2.
    """
    grid_layout.setHorizontalSpacing(FORM_GRID_H_SPACING)
    grid_layout.setVerticalSpacing(FORM_GRID_V_SPACING)
    grid_layout.setColumnMinimumWidth(0, FORM_LABEL_MIN_WIDTH)
    grid_layout.setColumnStretch(0, 0)
    grid_layout.setColumnStretch(1, 0)
    grid_layout.setColumnStretch(2, 1)


def configure_filter_grid(grid_layout, pair_count=2):
    """
    Multi-column filter grid with label/input pairs and a trailing stretch column.
    """
    grid_layout.setHorizontalSpacing(FORM_GRID_H_SPACING)
    grid_layout.setVerticalSpacing(FORM_GRID_V_SPACING)
    stretch_column = pair_count * 2
    for column in range(stretch_column):
        grid_layout.setColumnStretch(column, 0)
        if column % 2 == 0:
            grid_layout.setColumnMinimumWidth(column, FORM_LABEL_MIN_WIDTH)
    grid_layout.setColumnStretch(stretch_column, 1)


def create_button_row(*buttons):
    """Left-aligned button row with trailing stretch."""
    layout = QHBoxLayout()
    layout.setSpacing(BUTTON_SPACING)
    for button in buttons:
        layout.addWidget(button)
    layout.addStretch(1)
    return layout


def create_toolbar_row(left_widgets, right_widgets):
    """Status/content on the left, actions aligned on the right."""
    layout = QHBoxLayout()
    layout.setSpacing(BUTTON_SPACING)
    for widget in left_widgets:
        layout.addWidget(widget)
    layout.addStretch(1)
    for widget in right_widgets:
        layout.addWidget(widget)
    return layout


def create_path_row(path_input, browse_button):
    """Path input with browse button, capped to a readable width."""
    layout = QHBoxLayout()
    layout.setSpacing(BUTTON_SPACING)
    style_path_line_edit(path_input)
    layout.addWidget(path_input)
    layout.addWidget(browse_button)
    return layout


def configure_window(widget, title, min_width, min_height):
    """Configure a top-level screen with sensible minimum size."""
    widget.setWindowTitle(title)
    widget.setMinimumSize(min_width, min_height)
    widget.setWindowFlags(Qt.Window)
    widget._sms_start_maximized = True
    _install_maximize_on_show(widget)


def apply_maximized_state(window):
    """Force a top-level window to use the full available desktop area."""
    if not getattr(window, "_sms_start_maximized", True):
        return

    screen = QApplication.primaryScreen()
    if screen is not None:
        window.setGeometry(screen.availableGeometry())

    window.setWindowState(Qt.WindowMaximized)
    window.raise_()
    window.activateWindow()


def _install_maximize_on_show(widget):
    """Ensure every configured screen re-applies maximized state when shown."""
    if getattr(widget, "_sms_maximize_hook_installed", False):
        return

    widget._sms_maximize_hook_installed = True
    original_show_event = widget.showEvent

    def show_event(event):
        original_show_event(event)
        apply_maximized_state(widget)

    widget.showEvent = show_event


def show_window(window):
    """Show a screen maximized so it uses the full desktop area."""
    window.show()
    apply_maximized_state(window)
    QTimer.singleShot(0, lambda: apply_maximized_state(window))


def restore_window(window):
    """Re-show a hidden screen and keep it maximized."""
    show_window(window)
