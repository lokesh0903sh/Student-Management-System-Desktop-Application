"""
Performance review screen.

Phase 33: Display optimization cache statistics and recommendations.
"""

import sqlite3

from PySide2.QtWidgets import (
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception
from screens.ui_styles import (
    apply_window_layout,
    configure_window,
    restore_window,
    create_button_row,
    style_primary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.analytics_service import get_dashboard_analytics
from exceptions import DatabaseError
from services.performance_service import get_performance_stats, refresh_student_cache


class PerformanceReviewWindow(QWidget):
    """Screen summarizing performance optimizations and cache health."""

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._refresh_view()

    def _setup_window(self):
        configure_window(
            self,
            "Performance Review - Student Management System",
            min_width=760,
            min_height=560,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Performance Review")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Dictionary, set, and Counter caches reduce repeated database access"
        )
        style_subtitle_label(self.subtitle_label)

        self.stats_label = QLabel("")
        self.stats_label.setWordWrap(True)
        style_summary_label(self.stats_label)

        self.refresh_button = QPushButton("Refresh Cache Stats")
        style_primary_button(self.refresh_button)

        recommendations_group = QGroupBox("Optimization Recommendations")
        recommendations_text = QLabel(
            "Database queries: student/report/analytics data is loaded in batches and "
            "indexed with dictionaries.\n"
            "Search: advanced search uses dictionary cache plus set indexes for grade "
            "and attendance filters.\n"
            "Dashboard analytics: Counter snapshots are cached per date.\n"
            "Reporting: one connection prepares all export rows.\n\n"
            "Memory vs performance: caches use extra RAM to avoid repeated O(n) SQL "
            "scans during frequent UI actions."
        )
        recommendations_text.setWordWrap(True)
        recommendations_layout = QVBoxLayout()
        recommendations_layout.addWidget(recommendations_text)
        recommendations_group.setLayout(recommendations_layout)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.stats_label)
        main_layout.addWidget(self.refresh_button)
        main_layout.addWidget(recommendations_group)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.refresh_button.clicked.connect(self._refresh_view)

    def _refresh_view(self):
        try:
            refresh_student_cache()
            stats = get_performance_stats()
            analytics = get_dashboard_analytics()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.stats_label.setText("Unable to load performance statistics.")
            return

        self.stats_label.setText(
            "Cache health:\n"
            f"- Student cache loaded: {stats['student_cache_loaded']}\n"
            f"- Students cached: {stats['student_cache_size']}\n"
            f"- Unique courses (set): {stats['unique_courses_cached']}\n"
            f"- Analytics cache dates: {stats['analytics_cache_dates']}\n"
            f"- Report cache loaded: {stats['report_cache_loaded']}\n"
            f"- Report rows cached: students={stats['report_student_rows']}, "
            f"attendance={stats['report_attendance_rows']}, "
            f"marks={stats['report_marks_rows']}\n"
            f"- Dashboard total students: {analytics['total_students']}\n"
            f"- Dashboard average marks: {analytics['average_marks']}%"
        )

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
