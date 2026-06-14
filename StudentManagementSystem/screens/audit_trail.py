"""
Audit trail screen.

Phase 44: View persistent change history from the audit_logs table.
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
    configure_content_table,
    configure_window,
    restore_window,
    create_toolbar_row,
    style_secondary_button,
    style_subtitle_label,
    style_summary_label,
    style_table,
    style_title_label,
)
from services.audit_service import get_audit_logs


class AuditTrailWindow(QWidget):
    """Screen that displays the persistent audit trail."""

    COLUMN_HEADERS = [
        "Timestamp",
        "User",
        "Action",
        "Field",
        "Old Value",
        "New Value",
    ]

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
            "Audit Trail - Student Management System",
            min_width=1020,
            min_height=580,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Audit Trail")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel(
            "Persistent change history — user, action, old value, new value, timestamp"
        )
        style_subtitle_label(self.subtitle_label)

        self.summary_label = QLabel("")
        self.summary_label.setWordWrap(True)
        style_summary_label(self.summary_label)

        self.refresh_button = QPushButton("Refresh")
        style_secondary_button(self.refresh_button)

        header_layout = create_toolbar_row(
            [self.summary_label],
            [self.refresh_button],
        )

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.COLUMN_HEADERS))
        self.table.setHorizontalHeaderLabels(self.COLUMN_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        configure_content_table(self.table, stretch_column=4)

        info_group = QGroupBox("Change Tracking")
        info_text = QLabel(
            "Each row records one field change. Example: Name changed from "
            "'Lokesh' to 'Lokesh Sharma' by the logged-in user."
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

    def _populate_table(self, logs):
        self.table.setRowCount(len(logs))
        for row_index, entry in enumerate(logs):
            values = [
                entry.timestamp,
                entry.username,
                entry.action,
                entry.field_name or "-",
                entry.old_value or "-",
                entry.new_value or "-",
            ]
            for column_index, value in enumerate(values):
                self.table.setItem(row_index, column_index, QTableWidgetItem(value))
        self.table.resizeColumnsToContents()

    def _load_logs(self):
        logs = get_audit_logs()
        self._populate_table(logs)
        self.summary_label.setText(f"Showing {len(logs)} most recent audit entries.")

    def closeEvent(self, event):
        if self._dashboard is not None:
            restore_window(self._dashboard)
            self._dashboard.refresh_statistics()
        super().closeEvent(event)
