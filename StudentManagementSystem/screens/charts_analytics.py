"""
Charts and analytics screen.

Phase 29: Visualize course, attendance, and marks analytics with Matplotlib.
"""

import sqlite3

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PySide2.QtWidgets import (
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception
from screens.ui_styles import (
    restore_window,
    BUTTON_SPACING,
    apply_window_layout,
    configure_window,
    create_toolbar_row,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.charts_service import (
    create_attendance_percentage_figure,
    create_course_wise_students_figure,
    create_marks_distribution_figure,
    get_chart_analytics_summary,
)
from exceptions import DatabaseError


class ChartsAnalyticsWindow(QWidget):
    """Screen for displaying Matplotlib analytics charts."""

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._canvas = None
        self._current_view = "course"
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_course_chart()

    def _setup_window(self):
        configure_window(
            self,
            "Charts & Analytics - Student Management System",
            min_width=920,
            min_height=680,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Charts & Analytics")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Visual analytics built from Counter and dictionary aggregation"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("Chart summary will appear here.")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.course_chart_button = QPushButton("Course Wise Students")
        self.attendance_chart_button = QPushButton("Attendance Percentage")
        self.marks_chart_button = QPushButton("Marks Distribution")
        self.refresh_button = QPushButton("Refresh Chart")
        style_primary_button(self.course_chart_button)
        style_secondary_button(self.attendance_chart_button)
        style_secondary_button(self.marks_chart_button)
        style_secondary_button(self.refresh_button)

        action_layout = create_toolbar_row(
            [
                self.course_chart_button,
                self.attendance_chart_button,
                self.marks_chart_button,
            ],
            [self.refresh_button],
        )

        info_group = QGroupBox("Chart Generation Pipeline")
        info_text = QLabel(
            "1. Load records from services\n"
            "2. Aggregate with Counter / dictionary\n"
            "3. Build a Matplotlib figure\n"
            "4. Render the figure in the Qt canvas"
        )
        info_text.setWordWrap(True)
        info_layout = QVBoxLayout()
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)

        self.chart_frame = QFrame()
        self.chart_frame.setFrameShape(QFrame.StyledPanel)
        self.chart_layout = QVBoxLayout()
        self.chart_layout.setContentsMargins(8, 8, 8, 8)
        self.chart_frame.setLayout(self.chart_layout)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.summary_label)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)
        main_layout.addWidget(self.chart_frame, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.course_chart_button.clicked.connect(self._load_course_chart)
        self.attendance_chart_button.clicked.connect(self._load_attendance_chart)
        self.marks_chart_button.clicked.connect(self._load_marks_chart)
        self.refresh_button.clicked.connect(self._reload_current_chart)

    def _refresh_summary(self):
        try:
            summary = get_chart_analytics_summary()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.summary_label.setText("Unable to load chart analytics summary.")
            return

        course_count = len(summary["course_wise_students"])
        attendance_total = summary["attendance_percentage"]["total_records"]
        marks_total = sum(summary["marks_distribution"].values())

        self.summary_label.setText(
            "Aggregated analytics ready:\n"
            f"- Courses tracked: {course_count}\n"
            f"- Attendance records: {attendance_total}\n"
            f"- Marks records in distribution: {marks_total}"
        )

    def _render_figure(self, figure):
        if self._canvas is not None:
            self.chart_layout.removeWidget(self._canvas)
            self._canvas.deleteLater()
            self._canvas = None

        self._canvas = FigureCanvas(figure)
        self.chart_layout.addWidget(self._canvas)

    def _reload_current_chart(self):
        if self._current_view == "attendance":
            self._load_attendance_chart()
        elif self._current_view == "marks":
            self._load_marks_chart()
        else:
            self._load_course_chart()

    def _load_course_chart(self):
        self._current_view = "course"
        try:
            figure = create_course_wise_students_figure()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._render_figure(figure)
        self._refresh_summary()

    def _load_attendance_chart(self):
        self._current_view = "attendance"
        try:
            figure = create_attendance_percentage_figure()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._render_figure(figure)
        self._refresh_summary()

    def _load_marks_chart(self):
        self._current_view = "marks"
        try:
            figure = create_marks_distribution_figure()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            return

        self._render_figure(figure)
        self._refresh_summary()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
