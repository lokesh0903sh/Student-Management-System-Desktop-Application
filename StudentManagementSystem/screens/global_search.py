"""
Global search screen.

Phase 55: Single search box querying students, attendance, marks, and courses.
"""

import sqlite3

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QAbstractItemView,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from exceptions import DatabaseError
from screens.error_handler import handle_database_exception
from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_window,
    restore_window,
    create_button_row,
    create_toolbar_row,
    style_field_label,
    style_line_edit,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_title_label,
)
from services.global_search_service import get_global_search_index_stats, search_global


class GlobalSearchWindow(QWidget):
    """Screen for cross-module search with one query box."""

    COLUMN_HEADERS = ["Type", "Title", "Details", "Reference"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._update_index_summary()

    def _setup_window(self):
        configure_window(
            self,
            "Global Search - Student Management System",
            min_width=980,
            min_height=580,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Global Search")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Search students, attendance, marks, and courses from one place"
        )
        style_subtitle_label(self.subtitle_label)

        self.index_summary_label = QLabel("")
        self.index_summary_label.setWordWrap(True)
        style_summary_label(self.index_summary_label)

        self.search_label = QLabel("Search")
        style_field_label(self.search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by student, course, subject, date, status, marks..."
        )
        style_line_edit(self.search_input)

        self.search_button = QPushButton("Search")
        self.clear_button = QPushButton("Clear")
        style_primary_button(self.search_button)
        style_secondary_button(self.clear_button)

        self.results_summary_label = QLabel("Enter a search term to begin.")
        style_summary_label(self.results_summary_label)

        search_layout = QHBoxLayout()
        search_layout.setSpacing(BUTTON_SPACING)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.clear_button)
        search_layout.addStretch(1)

        info_group = QGroupBox("Search Index")
        info_text = QLabel(
            "Results are built from an in-memory index loaded from all modules. "
            "One query scans students, attendance records, marks, and courses."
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
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft)
        self.table.verticalHeader().setVisible(False)
        configure_content_table(self.table, stretch_column=2)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addWidget(self.index_summary_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.search_label)
        main_layout.addLayout(search_layout)
        main_layout.addWidget(info_group)
        main_layout.addWidget(self.results_summary_label)
        main_layout.addWidget(self.table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.search_button.clicked.connect(self._handle_search)
        self.clear_button.clicked.connect(self._handle_clear)
        self.search_input.returnPressed.connect(self._handle_search)

    def _update_index_summary(self):
        try:
            stats = get_global_search_index_stats()
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.index_summary_label.setText("Unable to load search index statistics.")
            return

        by_entity = stats["by_entity"]
        self.index_summary_label.setText(
            "Indexed records: "
            f"{stats['total_records']} total — "
            f"Students: {by_entity.get('Student', 0)}, "
            f"Attendance: {by_entity.get('Attendance', 0)}, "
            f"Marks: {by_entity.get('Marks', 0)}, "
            f"Courses: {by_entity.get('Course', 0)}"
        )

    def _populate_table(self, results):
        self.table.setRowCount(len(results))
        for row_index, result in enumerate(results):
            values = [
                result.entity_type,
                result.title,
                result.summary,
                result.reference,
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _handle_search(self):
        query = self.search_input.text().strip()
        if not query:
            self.results_summary_label.setText("Enter a search term to begin.")
            self.table.setRowCount(0)
            return

        try:
            results = search_global(query)
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self.table.setRowCount(0)
            return

        self._populate_table(results)
        self.results_summary_label.setText(
            f"Found {len(results)} result(s) for '{query}'."
        )
        self._update_index_summary()

    def _handle_clear(self):
        self.search_input.clear()
        self.table.setRowCount(0)
        self.results_summary_label.setText("Enter a search term to begin.")
        self.search_input.setFocus()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
