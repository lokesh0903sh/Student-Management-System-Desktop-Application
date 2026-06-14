"""
Top performers screen.

Phase 25: View top 5, top 10, and highest-percentage students via heap ranking.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception
from screens.ui_styles import (
    restore_window,
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_window,
    create_toolbar_row,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from exceptions import DatabaseError
from services.top_performers_service import (
    get_highest_percentage,
    get_top_10_students,
    get_top_5_students,
)


class TopPerformersWindow(QWidget):
    """Screen for viewing heap-ranked top-performing students."""

    COLUMN_HEADERS = [
        "Rank",
        "Student ID",
        "Name",
        "Course",
        "Total",
        "Max Total",
        "Percentage",
        "Grade",
    ]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._current_view = "top_5"
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_top_5()

    def _setup_window(self):
        configure_window(
            self,
            "Top Performers - Student Management System",
            min_width=980,
            min_height=600,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Top Performers")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Students ranked by highest percentage using a heap priority queue"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("Highest Percentage: —")
        style_summary_label(self.summary_label)

        self.top_5_button = QPushButton("Top 5 Students")
        self.top_10_button = QPushButton("Top 10 Students")
        self.highest_button = QPushButton("Highest Percentage")
        self.refresh_button = QPushButton("Refresh")
        style_primary_button(self.top_5_button)
        style_secondary_button(self.top_10_button)
        style_secondary_button(self.highest_button)
        style_secondary_button(self.refresh_button)

        action_layout = create_toolbar_row(
            [self.top_5_button, self.top_10_button, self.highest_button],
            [self.refresh_button],
        )

        info_group = QGroupBox("Heap Ranking")
        info_text = QLabel(
            "Rankings use heapq with a size-k min-heap. Only the best k students "
            "are kept in memory, giving O(n log k) performance instead of sorting "
            "every student."
        )
        info_text.setWordWrap(True)
        info_layout = QVBoxLayout()
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)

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
        configure_content_table(self.table, stretch_column=2)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.summary_label)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)
        main_layout.addWidget(self.table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.top_5_button.clicked.connect(self._load_top_5)
        self.top_10_button.clicked.connect(self._load_top_10)
        self.highest_button.clicked.connect(self._load_highest)
        self.refresh_button.clicked.connect(self._reload_current_view)

    def _reload_current_view(self):
        if self._current_view == "top_10":
            self._load_top_10()
        elif self._current_view == "highest":
            self._load_highest()
        else:
            self._load_top_5()

    def _update_summary(self, performers):
        if not performers:
            self.summary_label.setText("Highest Percentage: No marks data available")
            return

        best = performers[0]
        self.summary_label.setText(
            "Highest Percentage: "
            f"{best['name']} ({best['student_id']}) — {best['percentage']}% ({best['grade']})"
        )

    def _populate_table(self, performers):
        self.table.setRowCount(len(performers))

        for row_index, performer in enumerate(performers):
            values = [
                str(row_index + 1),
                performer["student_id"],
                performer["name"],
                performer["course"] or "-",
                str(performer["total"]),
                str(performer["max_total"]),
                f"{performer['percentage']}%",
                performer["grade"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.table.setItem(row_index, column_index, item)

        self.table.resizeColumnsToContents()
        self._update_summary(performers)

    def _load_top_5(self):
        self._current_view = "top_5"
        try:
            performers = get_top_5_students()
            self._populate_table(performers)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def _load_top_10(self):
        self._current_view = "top_10"
        try:
            performers = get_top_10_students()
            self._populate_table(performers)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def _load_highest(self):
        self._current_view = "highest"
        try:
            highest = get_highest_percentage()
            performers = [highest] if highest is not None else []
            self._populate_table(performers)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
