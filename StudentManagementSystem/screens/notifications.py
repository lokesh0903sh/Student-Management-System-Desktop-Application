"""
Notifications screen.

Phase 22: View and process pending notifications from the FIFO deque queue.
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
from services.notification_service import notification_service


class NotificationsWindow(QWidget):
    """Screen for viewing and processing pending notifications."""

    COLUMN_HEADERS = ["Timestamp", "Type", "Title", "Message"]

    def __init__(self, dashboard=None, parent=None):
        super().__init__(parent)
        self._dashboard = dashboard
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._load_notifications()

    def _setup_window(self):
        configure_window(
            self,
            "Notifications - Student Management System",
            min_width=960,
            min_height=560,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Notification Center")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Pending notifications are processed in FIFO order"
        )
        style_subtitle_label(self.subtitle_label)

        self.queue_size_label = QLabel("Pending Notifications: 0")
        style_status_chip(self.queue_size_label)

        self.refresh_button = QPushButton("Refresh")
        self.process_next_button = QPushButton("Process Next (FIFO)")
        style_secondary_button(self.refresh_button)
        style_primary_button(self.process_next_button)

        header_layout = create_toolbar_row(
            [self.queue_size_label],
            [self.refresh_button, self.process_next_button],
        )

        info_group = QGroupBox("FIFO Notification Processing")
        info_text = QLabel(
            "New notifications are appended to the queue. "
            "'Process Next (FIFO)' handles the oldest notification first."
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
        self.table.verticalHeader().setVisible(False)
        configure_content_table(self.table, stretch_column=3)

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
        self.refresh_button.clicked.connect(self._load_notifications)
        self.process_next_button.clicked.connect(self._handle_process_next)

    def _populate_table(self, notifications):
        self.table.setRowCount(len(notifications))
        for row_index, notification in enumerate(notifications):
            values = [
                notification.timestamp,
                notification.notification_type,
                notification.title,
                notification.message,
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _load_notifications(self):
        notifications = notification_service.get_pending_notifications()
        self._populate_table(notifications)
        self.queue_size_label.setText(
            f"Pending Notifications: {notification_service.get_queue_size()}"
        )
        self.process_next_button.setEnabled(
            notification_service.has_pending_notifications()
        )

    def _handle_process_next(self):
        processed = notification_service.process_next()
        if processed is None:
            self._load_notifications()
            return
        self._load_notifications()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
