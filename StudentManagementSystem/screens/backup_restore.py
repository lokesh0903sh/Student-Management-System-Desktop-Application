"""
Backup and restore screen.

Phase 31: Backup and recover the SQLite database with FIFO queue tracking.
"""

import sqlite3

from PySide2.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception, show_validation_error
from screens.ui_styles import (
    restore_window,
    BUTTON_SPACING,
    apply_window_layout,
    configure_content_table,
    configure_window,
    create_button_row,
    create_toolbar_row,
    style_danger_button,
    style_primary_button,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_table,
    style_title_label,
)
from services.backup_service import (
    backup_database,
    build_default_backup_path,
    get_backup_queue_items,
    get_backup_queue_size,
    get_backups_dir,
    list_available_backups,
    restore_database,
)
from exceptions import BackupRestoreError, DatabaseError


class BackupRestoreWindow(QWidget):
    """Screen for SQLite database backup and restore operations."""

    QUEUE_HEADERS = ["Timestamp", "Operation", "Status", "Destination", "Message"]
    BACKUP_FILTER = "SQLite Database (*.db)"
    RESTORE_FILTER = "SQLite Backup (*.db)"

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
            "Backup & Restore - Student Management System",
            min_width=980,
            min_height=640,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Backup & Restore")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Backup and recover the SQLite database with FIFO queue tracking"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("Backup summary will appear here.")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.backup_button = QPushButton("Backup Database")
        self.restore_button = QPushButton("Restore Database")
        self.refresh_button = QPushButton("Refresh")
        style_primary_button(self.backup_button)
        style_danger_button(self.restore_button)
        style_secondary_button(self.refresh_button)

        action_layout = create_toolbar_row(
            [self.backup_button, self.restore_button],
            [self.refresh_button],
        )

        info_group = QGroupBox("Workflow")
        info_text = QLabel(
            "Backup workflow: validate database -> enqueue operation -> copy SQLite file.\n"
            "Recovery workflow: validate backup -> safety snapshot -> enqueue restore -> "
            "replace database -> refresh caches."
        )
        info_text.setWordWrap(True)
        info_layout = QVBoxLayout()
        info_layout.addWidget(info_text)
        info_group.setLayout(info_layout)

        self.queue_table = QTableWidget()
        self.queue_table.setColumnCount(len(self.QUEUE_HEADERS))
        self.queue_table.setHorizontalHeaderLabels(self.QUEUE_HEADERS)
        self.queue_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.queue_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.queue_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.queue_table.setAlternatingRowColors(True)
        self.queue_table.verticalHeader().setVisible(False)
        configure_content_table(self.queue_table, stretch_column=3)

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.summary_label)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(info_group)
        main_layout.addWidget(QLabel("Backup Queue (FIFO)"))
        main_layout.addWidget(self.queue_table, stretch=1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.backup_button.clicked.connect(self._handle_backup)
        self.restore_button.clicked.connect(self._handle_restore)
        self.refresh_button.clicked.connect(self._refresh_view)

    def _populate_queue_table(self):
        queue_items = get_backup_queue_items()
        self.queue_table.setRowCount(len(queue_items))

        for row_index, record in enumerate(queue_items):
            values = [
                record["timestamp"],
                record["operation"],
                record["status"],
                record["destination_path"],
                record["message"],
            ]
            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                self.queue_table.setItem(row_index, column_index, item)

        self.queue_table.resizeColumnsToContents()

    def _refresh_view(self):
        backups = list_available_backups()
        self.summary_label.setText(
            "Backup status:\n"
            f"- Default backup folder: {get_backups_dir()}\n"
            f"- Available backup files: {len(backups)}\n"
            f"- Queued operations: {get_backup_queue_size()}"
        )
        self._populate_queue_table()

    def _handle_backup(self):
        default_path = build_default_backup_path()
        destination, _ = QFileDialog.getSaveFileName(
            self,
            "Backup SQLite Database",
            default_path,
            self.BACKUP_FILTER,
        )
        if not destination.strip():
            return

        try:
            saved_path = backup_database(destination.strip())
        except BackupRestoreError as error:
            show_validation_error(self, error.message)
            self._refresh_view()
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._refresh_view()
            return

        QMessageBox.information(
            self,
            "Backup Successful",
            f"Database backup created successfully:\n{saved_path}",
        )
        self._refresh_view()

    def _handle_restore(self):
        backups = list_available_backups()
        start_dir = get_backups_dir() if backups else ""
        source, _ = QFileDialog.getOpenFileName(
            self,
            "Restore SQLite Database",
            start_dir,
            self.RESTORE_FILTER,
        )
        if not source.strip():
            return

        reply = QMessageBox.warning(
            self,
            "Confirm Restore",
            (
                "Restoring will replace the current database with the selected backup.\n\n"
                "A safety snapshot will be created automatically before restore.\n\n"
                "Do you want to continue?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        try:
            restore_database(source.strip())
        except BackupRestoreError as error:
            show_validation_error(self, error.message)
            self._refresh_view()
            return
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            self._refresh_view()
            return

        QMessageBox.information(
            self,
            "Restore Successful",
            "The database has been restored successfully.\n"
            "Application caches were refreshed from the restored data.",
        )
        self._refresh_view()

        if self._dashboard is not None:
            self._dashboard.refresh_statistics()

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
