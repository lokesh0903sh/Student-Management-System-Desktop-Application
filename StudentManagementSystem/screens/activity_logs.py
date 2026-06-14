"""
Activity logs screen.

Phase 20: View the FIFO activity stream stored in collections.deque.
"""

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

from screens.ui_styles import (
    BUTTON_SPACING,
    apply_window_layout,
    configure_window,
    restore_window,
    configure_content_table,
    create_toolbar_row,
    style_primary_button,
    style_secondary_button,
    style_status_chip,
    style_subtitle_label,
    style_table,
    style_title_label,
)
from services.activity_log_service import (
    get_activity_queue_size,
    get_recent_activity_logs,
    process_next_activity,
)


class ActivityLogsWindow(QWidget):
    """Screen that displays the application activity stream."""

    COLUMN_HEADERS = ["Timestamp", "Action", "User", "Message"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_logs()

    def _setup_window(self):
        configure_window(
            self,
            "Activity Logs - Student Management System",
            min_width=960,
            min_height=560,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Activity Logs")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "FIFO activity stream powered by collections.deque"
        )
        style_subtitle_label(self.subtitle_label)

        self.queue_size_label = QLabel("Queue Size: 0")
        style_status_chip(self.queue_size_label)

        self.refresh_button = QPushButton("Refresh")
        self.process_next_button = QPushButton("Process Next (FIFO)")
        style_secondary_button(self.refresh_button)
        style_primary_button(self.process_next_button)

        header_layout = create_toolbar_row(
            [self.queue_size_label],
            [self.refresh_button, self.process_next_button],
        )

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMN_HEADERS))
        self.table.setHorizontalHeaderLabels(self.COLUMN_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        configure_content_table(self.table, stretch_column=3)

        info_group = QGroupBox("FIFO Processing")
        info_text = QLabel(
            "New activities are appended to the queue. "
            "'Process Next (FIFO)' removes the oldest activity from the front."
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
        main_layout.addLayout(header_layout)
        main_layout.addWidget(info_group)
        main_layout.addWidget(self.table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.refresh_button.clicked.connect(self._load_logs)
        self.process_next_button.clicked.connect(self._handle_process_next)

    def _populate_table(self, logs):
        self.table.setRowCount(len(logs))
        for row_index, entry in enumerate(logs):
            values = [entry.timestamp, entry.action, entry.username, entry.message]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _load_logs(self):
        logs = get_recent_activity_logs()
        self._populate_table(logs)
        self.queue_size_label.setText(f"Queue Size: {get_activity_queue_size()}")

    def _handle_process_next(self):
        processed = process_next_activity()
        if processed is None:
            self.queue_size_label.setText("Queue Size: 0")
            self.table.setRowCount(0)
            return
        self._load_logs()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
