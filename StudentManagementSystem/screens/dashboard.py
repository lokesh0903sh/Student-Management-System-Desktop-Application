"""
Dashboard screen module.

Phase 7: Main dashboard with statistics, navigation buttons, and logout.
Phase 13: Safe handling of database errors when loading statistics.
Phase 14: Improved layout, spacing, and button styling.
Phase 19: Dashboard analytics via analytics service and Counter aggregation.
Phase 36: Role-based access control — hide and guard navigation by permission.
Phase 54: Session timeout enforcement and active-session validation before navigation.
Phase 55: Global search navigation across all modules.
"""

import sqlite3

from PySide2.QtCore import QTimer
from PySide2.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from screens.error_handler import handle_database_exception
from screens.ui_styles import (
    LAYOUT_SPACING,
    apply_window_layout,
    configure_action_button,
    configure_action_grid,
    configure_window,
    show_window,
    style_danger_button,
    style_panel_frame,
    style_primary_button,
    style_secondary_button,
    style_stat_card,
    style_subtitle_label,
    style_title_label,
)
from services.analytics_service import get_dashboard_analytics
from services.activity_log_service import log_logout
from services.auth_service import ensure_active_session, logout as auth_logout
from exceptions import DatabaseError, PermissionDeniedError, SessionExpiredError
from services.permission_service import (
    SCREEN_ACTIVITY_LOGS,
    SCREEN_ADD_STUDENT,
    SCREEN_ATTENDANCE,
    SCREEN_AUDIT_TRAIL,
    SCREEN_BACKUP_RESTORE,
    SCREEN_CHARTS,
    SCREEN_COURSES,
    SCREEN_EXPORT_REPORTS,
    SCREEN_GLOBAL_SEARCH,
    SCREEN_MARKS,
    SCREEN_NOTIFICATIONS,
    SCREEN_PDF_REPORTS,
    SCREEN_PERFORMANCE,
    SCREEN_SETTINGS,
    SCREEN_STUDENT_LIST,
    SCREEN_STUDENT_PHOTOS,
    SCREEN_TOP_PERFORMERS,
    can_access_screen,
    require_screen_access,
)


class DashboardWindow(QWidget):
    """Main dashboard shown after successful login."""

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self._user = user
        self._login_window = None
        self._session_timer = None
        self._action_layout = None
        self._navigation_buttons = []
        self._action_grid_columns = 4
        self._setup_window()
        self._setup_ui()
        self._connect_signals()
        self._apply_role_permissions()
        self._setup_session_timer()
        self._refresh_statistics()

    def refresh_statistics(self):
        """Public wrapper used when returning from other screens."""
        self._refresh_statistics()

    def _setup_window(self):
        configure_window(
            self,
            "Dashboard - Student Management System",
            min_width=920,
            min_height=620,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Student Management Dashboard")
        style_title_label(self.title_label)

        self.subtitle_label = QLabel("Analytics overview and quick actions")
        style_subtitle_label(self.subtitle_label)

        self.role_label = QLabel("")
        style_subtitle_label(self.role_label)

        self.stats_frame = QFrame()
        style_panel_frame(self.stats_frame)

        self.total_students_label = QLabel("Total Students: 0")
        self.present_today_label = QLabel("Present Today: 0")
        self.absent_today_label = QLabel("Absent Today: 0")
        self.total_courses_label = QLabel("Total Courses: 0")
        self.average_marks_label = QLabel("Average Marks: 0.0%")

        self._stat_labels = [
            self.total_students_label,
            self.present_today_label,
            self.absent_today_label,
            self.total_courses_label,
            self.average_marks_label,
        ]
        for label in self._stat_labels:
            style_stat_card(label)

        stats_layout = QGridLayout()
        stats_layout.setSpacing(LAYOUT_SPACING)
        stats_layout.setContentsMargins(20, 20, 20, 20)
        stats_layout.addWidget(self.total_students_label, 0, 0)
        stats_layout.addWidget(self.present_today_label, 0, 1)
        stats_layout.addWidget(self.absent_today_label, 0, 2)
        stats_layout.addWidget(self.total_courses_label, 0, 3)
        stats_layout.addWidget(self.average_marks_label, 0, 4)
        for column in range(5):
            stats_layout.setColumnStretch(column, 1)
        self.stats_frame.setLayout(stats_layout)

        self.actions_frame = QFrame()
        style_panel_frame(self.actions_frame)

        self.add_student_button = QPushButton("Add Student")
        self.student_list_button = QPushButton("Student List")
        self.global_search_button = QPushButton("Global Search")
        self.attendance_button = QPushButton("Attendance")
        self.marks_button = QPushButton("Marks")
        self.courses_button = QPushButton("Courses")
        self.activity_logs_button = QPushButton("Activity Logs")
        self.audit_trail_button = QPushButton("Audit Trail")
        self.notifications_button = QPushButton("Notifications")
        self.top_performers_button = QPushButton("Top Performers")
        self.student_photos_button = QPushButton("Student Photos")
        self.export_reports_button = QPushButton("Excel Export")
        self.pdf_reports_button = QPushButton("PDF Reports")
        self.charts_button = QPushButton("Charts & Analytics")
        self.settings_button = QPushButton("Settings")
        self.performance_button = QPushButton("Performance")
        self.backup_restore_button = QPushButton("Backup & Restore")
        self.logout_button = QPushButton("Logout")
        style_primary_button(self.add_student_button)
        style_secondary_button(self.student_list_button)
        style_secondary_button(self.global_search_button)
        style_secondary_button(self.attendance_button)
        style_secondary_button(self.marks_button)
        style_secondary_button(self.courses_button)
        style_secondary_button(self.activity_logs_button)
        style_secondary_button(self.audit_trail_button)
        style_secondary_button(self.notifications_button)
        style_secondary_button(self.top_performers_button)
        style_secondary_button(self.student_photos_button)
        style_secondary_button(self.export_reports_button)
        style_secondary_button(self.pdf_reports_button)
        style_secondary_button(self.charts_button)
        style_secondary_button(self.settings_button)
        style_secondary_button(self.performance_button)
        style_secondary_button(self.backup_restore_button)
        style_danger_button(self.logout_button)

        self._navigation_buttons = [
            self.add_student_button,
            self.student_list_button,
            self.global_search_button,
            self.attendance_button,
            self.marks_button,
            self.courses_button,
            self.activity_logs_button,
            self.audit_trail_button,
            self.notifications_button,
            self.top_performers_button,
            self.student_photos_button,
            self.export_reports_button,
            self.pdf_reports_button,
            self.charts_button,
            self.settings_button,
            self.performance_button,
            self.backup_restore_button,
        ]
        self._action_buttons = self._navigation_buttons + [self.logout_button]
        for button in self._action_buttons:
            configure_action_button(button)

        self._action_layout = QGridLayout()
        configure_action_grid(self._action_layout, columns=self._action_grid_columns)
        actions_inner = QVBoxLayout(self.actions_frame)
        actions_inner.setContentsMargins(20, 20, 20, 20)
        actions_inner.addLayout(self._action_layout)

        self._screen_button_map = {
            SCREEN_ADD_STUDENT: self.add_student_button,
            SCREEN_STUDENT_LIST: self.student_list_button,
            SCREEN_GLOBAL_SEARCH: self.global_search_button,
            SCREEN_ATTENDANCE: self.attendance_button,
            SCREEN_MARKS: self.marks_button,
            SCREEN_COURSES: self.courses_button,
            SCREEN_ACTIVITY_LOGS: self.activity_logs_button,
            SCREEN_AUDIT_TRAIL: self.audit_trail_button,
            SCREEN_NOTIFICATIONS: self.notifications_button,
            SCREEN_TOP_PERFORMERS: self.top_performers_button,
            SCREEN_STUDENT_PHOTOS: self.student_photos_button,
            SCREEN_EXPORT_REPORTS: self.export_reports_button,
            SCREEN_PDF_REPORTS: self.pdf_reports_button,
            SCREEN_CHARTS: self.charts_button,
            SCREEN_SETTINGS: self.settings_button,
            SCREEN_PERFORMANCE: self.performance_button,
            SCREEN_BACKUP_RESTORE: self.backup_restore_button,
        }

        main_layout = QVBoxLayout()
        apply_window_layout(main_layout)
        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.subtitle_label)
        main_layout.addWidget(self.role_label)
        main_layout.addSpacing(8)
        main_layout.addWidget(self.stats_frame)
        main_layout.addSpacing(20)
        main_layout.addStretch(1)
        main_layout.addWidget(self.actions_frame)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.add_student_button.clicked.connect(self._handle_add_student)
        self.student_list_button.clicked.connect(self._handle_student_list)
        self.global_search_button.clicked.connect(self._handle_global_search)
        self.attendance_button.clicked.connect(self._handle_attendance)
        self.marks_button.clicked.connect(self._handle_marks)
        self.courses_button.clicked.connect(self._handle_courses)
        self.activity_logs_button.clicked.connect(self._handle_activity_logs)
        self.audit_trail_button.clicked.connect(self._handle_audit_trail)
        self.notifications_button.clicked.connect(self._handle_notifications)
        self.top_performers_button.clicked.connect(self._handle_top_performers)
        self.student_photos_button.clicked.connect(self._handle_student_photos)
        self.export_reports_button.clicked.connect(self._handle_export_reports)
        self.pdf_reports_button.clicked.connect(self._handle_pdf_reports)
        self.charts_button.clicked.connect(self._handle_charts_analytics)
        self.settings_button.clicked.connect(self._handle_settings)
        self.performance_button.clicked.connect(self._handle_performance_review)
        self.backup_restore_button.clicked.connect(self._handle_backup_restore)
        self.logout_button.clicked.connect(self._handle_logout)

    def _setup_session_timer(self):
        """Monitor session inactivity and enforce configured timeout."""
        self._session_timer = QTimer(self)
        self._session_timer.setInterval(30000)
        self._session_timer.timeout.connect(self._check_session_timeout)
        self._session_timer.start()

    def _check_session_timeout(self):
        try:
            ensure_active_session()
        except SessionExpiredError:
            QMessageBox.warning(
                self,
                "Session Expired",
                "Your session has expired due to inactivity. Please log in again.",
            )
            self._handle_logout()

    def _apply_role_permissions(self):
        """Hide navigation buttons the current user is not authorized to use."""
        if self._user is None:
            return

        role_names = ", ".join(self._user.role_names()) or "Unknown"
        self.role_label.setText(
            f"Signed in as {self._user.username}  •  Role: {role_names}"
        )

        for screen_key, button in self._screen_button_map.items():
            allowed = can_access_screen(self._user.id, screen_key)
            button.setVisible(allowed)
            button.setEnabled(allowed)

        self._reflow_action_buttons()

    def _clear_action_layout(self):
        """Remove all widgets from the action grid without destroying them."""
        while self._action_layout.count():
            item = self._action_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(self)

    def _reflow_action_buttons(self):
        """
        Pack only visible navigation buttons into a compact grid.

        Hidden RBAC buttons no longer leave empty gaps in the layout.
        """
        self._clear_action_layout()

        visible_buttons = [
            button for button in self._navigation_buttons if button.isVisible()
        ]
        columns = self._action_grid_columns

        for index, button in enumerate(visible_buttons):
            row = index // columns
            column = index % columns
            self._action_layout.addWidget(button, row, column)

        logout_index = len(visible_buttons)
        logout_row = logout_index // columns
        logout_column = logout_index % columns
        self._action_layout.addWidget(
            self.logout_button,
            logout_row,
            logout_column,
        )

    def _guard_screen_access(self, screen_key):
        """
        Verify authorization before opening a screen.

        Returns:
            True if access is granted, False if denied (message already shown).
        """
        try:
            ensure_active_session()
        except SessionExpiredError:
            QMessageBox.warning(
                self,
                "Session Expired",
                "Your session has expired due to inactivity. Please log in again.",
            )
            self._handle_logout()
            return False

        if self._user is None:
            QMessageBox.warning(
                self,
                "Access Denied",
                "No authenticated user session found. Please log in again.",
            )
            return False

        try:
            require_screen_access(self._user.id, screen_key)
        except PermissionDeniedError as error:
            QMessageBox.warning(self, "Access Denied", error.message)
            return False

        return True

    def _refresh_statistics(self):
        try:
            analytics = get_dashboard_analytics()
            self.total_students_label.setText(
                f"Total Students: {analytics['total_students']}"
            )
            self.present_today_label.setText(
                f"Present Today: {analytics['present_today']}"
            )
            self.absent_today_label.setText(
                f"Absent Today: {analytics['absent_today']}"
            )
            self.total_courses_label.setText(
                f"Total Courses: {analytics['total_courses']}"
            )
            self.average_marks_label.setText(
                f"Average Marks: {analytics['average_marks']}%"
            )
        except (DatabaseError, sqlite3.Error) as error:
            handle_database_exception(self, error)
            for label in self._stat_labels:
                label.setText(label.text().split(":")[0] + ": --")

    def showEvent(self, event):
        super().showEvent(event)
        try:
            ensure_active_session()
        except SessionExpiredError:
            QMessageBox.warning(
                self,
                "Session Expired",
                "Your session has expired due to inactivity. Please log in again.",
            )
            self._handle_logout()
            return
        self._refresh_statistics()

    def _handle_add_student(self):
        if not self._guard_screen_access(SCREEN_ADD_STUDENT):
            return
        from screens.student_form import StudentFormWindow

        self._student_form = StudentFormWindow(dashboard=self)
        show_window(self._student_form)
        self.hide()

    def _handle_student_list(self):
        if not self._guard_screen_access(SCREEN_STUDENT_LIST):
            return
        from screens.student_list import StudentListWindow

        self._student_list = StudentListWindow(dashboard=self)
        show_window(self._student_list)
        self.hide()

    def _handle_global_search(self):
        if not self._guard_screen_access(SCREEN_GLOBAL_SEARCH):
            return
        from screens.global_search import GlobalSearchWindow

        self._global_search_window = GlobalSearchWindow(dashboard=self)
        show_window(self._global_search_window)
        self.hide()

    def _handle_attendance(self):
        if not self._guard_screen_access(SCREEN_ATTENDANCE):
            return
        from screens.attendance import AttendanceWindow

        self._attendance_window = AttendanceWindow(dashboard=self)
        show_window(self._attendance_window)
        self.hide()

    def _handle_marks(self):
        if not self._guard_screen_access(SCREEN_MARKS):
            return
        from screens.marks import MarksWindow

        self._marks_window = MarksWindow(dashboard=self)
        show_window(self._marks_window)
        self.hide()

    def _handle_courses(self):
        if not self._guard_screen_access(SCREEN_COURSES):
            return
        from screens.courses import CourseWindow

        self._courses_window = CourseWindow(dashboard=self)
        show_window(self._courses_window)
        self.hide()

    def _handle_activity_logs(self):
        if not self._guard_screen_access(SCREEN_ACTIVITY_LOGS):
            return
        from screens.activity_logs import ActivityLogsWindow

        self._activity_logs_window = ActivityLogsWindow(dashboard=self)
        show_window(self._activity_logs_window)
        self.hide()

    def _handle_audit_trail(self):
        if not self._guard_screen_access(SCREEN_AUDIT_TRAIL):
            return
        from screens.audit_trail import AuditTrailWindow

        self._audit_trail_window = AuditTrailWindow(dashboard=self)
        show_window(self._audit_trail_window)
        self.hide()

    def _handle_notifications(self):
        if not self._guard_screen_access(SCREEN_NOTIFICATIONS):
            return
        from screens.notifications import NotificationsWindow

        self._notifications_window = NotificationsWindow(dashboard=self)
        show_window(self._notifications_window)
        self.hide()

    def _handle_top_performers(self):
        if not self._guard_screen_access(SCREEN_TOP_PERFORMERS):
            return
        from screens.top_performers import TopPerformersWindow

        self._top_performers_window = TopPerformersWindow(dashboard=self)
        show_window(self._top_performers_window)
        self.hide()

    def _handle_student_photos(self):
        if not self._guard_screen_access(SCREEN_STUDENT_PHOTOS):
            return
        from screens.student_photos import StudentPhotosWindow

        self._student_photos_window = StudentPhotosWindow(dashboard=self)
        show_window(self._student_photos_window)
        self.hide()

    def _handle_export_reports(self):
        if not self._guard_screen_access(SCREEN_EXPORT_REPORTS):
            return
        from screens.export_reports import ExportReportsWindow

        self._export_reports_window = ExportReportsWindow(dashboard=self)
        show_window(self._export_reports_window)
        self.hide()

    def _handle_pdf_reports(self):
        if not self._guard_screen_access(SCREEN_PDF_REPORTS):
            return
        from screens.pdf_reports import PdfReportsWindow

        self._pdf_reports_window = PdfReportsWindow(dashboard=self)
        show_window(self._pdf_reports_window)
        self.hide()

    def _handle_charts_analytics(self):
        if not self._guard_screen_access(SCREEN_CHARTS):
            return
        from screens.charts_analytics import ChartsAnalyticsWindow

        self._charts_window = ChartsAnalyticsWindow(dashboard=self)
        show_window(self._charts_window)
        self.hide()

    def _handle_settings(self):
        if not self._guard_screen_access(SCREEN_SETTINGS):
            return
        from screens.settings import SettingsWindow

        self._settings_window = SettingsWindow(dashboard=self)
        show_window(self._settings_window)
        self.hide()

    def _handle_performance_review(self):
        if not self._guard_screen_access(SCREEN_PERFORMANCE):
            return
        from screens.performance_review import PerformanceReviewWindow

        self._performance_window = PerformanceReviewWindow(dashboard=self)
        show_window(self._performance_window)
        self.hide()

    def _handle_backup_restore(self):
        if not self._guard_screen_access(SCREEN_BACKUP_RESTORE):
            return
        from screens.backup_restore import BackupRestoreWindow

        self._backup_restore_window = BackupRestoreWindow(dashboard=self)
        show_window(self._backup_restore_window)
        self.hide()

    def _handle_logout(self):
        if self._session_timer is not None:
            self._session_timer.stop()
        username = self._user.username if self._user else "unknown"
        log_logout(username)
        auth_logout()
        from screens.login import LoginWindow

        self._login_window = LoginWindow()
        show_window(self._login_window)
        self.close()
