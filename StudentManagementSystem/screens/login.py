"""
Login screen module.

Phase 3: Username/password form with validation and login logic.
Phase 14: Improved layout, spacing, and alignment.
Phase 36: Database-backed authentication with RBAC session.
Phase 54: bcrypt authentication, failed-login lockout, and role verification.
"""

from PySide2.QtCore import Qt
from PySide2.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from exceptions import AccountLockedError, AuthenticationError
from screens.dashboard import DashboardWindow
from services.activity_log_service import log_login
from services.auth_service import authenticate
from screens.ui_styles import (
    configure_form_grid,
    configure_window,
    show_window,
    style_field_label,
    style_line_edit,
    style_login_card,
    style_primary_button,
    style_subtitle_label,
    style_title_label,
)


class LoginWindow(QWidget):
    """Login screen with username, password, and validation."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._dashboard = None
        self._setup_window()
        self._setup_ui()
        self._connect_signals()

    def _setup_window(self):
        configure_window(
            self,
            "Login - Student Management System",
            min_width=480,
            min_height=420,
        )

    def _setup_ui(self):
        self.title_label = QLabel("Student Management System")
        style_title_label(self.title_label)
        self.title_label.setAlignment(Qt.AlignHCenter)

        self.subtitle_label = QLabel(
            "Sign in to continue  •  admin / teacher / staff"
        )
        style_subtitle_label(self.subtitle_label)
        self.subtitle_label.setAlignment(Qt.AlignHCenter)

        self.username_label = QLabel("Username")
        style_field_label(self.username_label)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        style_line_edit(self.username_input)
        self.username_input.setMaximumWidth(16777215)

        self.password_label = QLabel("Password")
        style_field_label(self.password_label)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        style_line_edit(self.password_input)
        self.password_input.setMaximumWidth(16777215)

        self.login_button = QPushButton("Login")
        style_primary_button(self.login_button)

        form_layout = QGridLayout()
        configure_form_grid(form_layout)
        form_layout.addWidget(self.username_label, 0, 0, Qt.AlignRight)
        form_layout.addWidget(self.username_input, 0, 1)
        form_layout.addWidget(self.password_label, 1, 0, Qt.AlignRight)
        form_layout.addWidget(self.password_input, 1, 1)

        card = QFrame()
        style_login_card(card)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(36, 32, 36, 32)
        card_layout.setSpacing(18)
        card_layout.addWidget(self.title_label)
        card_layout.addWidget(self.subtitle_label)
        card_layout.addSpacing(4)
        card_layout.addLayout(form_layout)
        card_layout.addWidget(self.login_button)

        center_row = QHBoxLayout()
        center_row.addStretch(1)
        center_row.addWidget(card)
        center_row.addStretch(1)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.addStretch(1)
        main_layout.addLayout(center_row)
        main_layout.addStretch(1)

        self.setLayout(main_layout)

    def _connect_signals(self):
        self.login_button.clicked.connect(self._handle_login)
        self.password_input.returnPressed.connect(self._handle_login)

    def _handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Username is required. Please enter your username.",
            )
            self.username_input.setFocus()
            return

        if not password:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Password is required. Please enter your password.",
            )
            self.password_input.setFocus()
            return

        try:
            user = authenticate(username, password)
        except AccountLockedError as error:
            QMessageBox.critical(self, "Account Locked", error.message)
            self.password_input.clear()
            self.password_input.setFocus()
            return
        except AuthenticationError as error:
            QMessageBox.critical(self, "Login Failed", error.message)
            self.password_input.clear()
            self.password_input.setFocus()
            return

        self._open_dashboard(user)

    def _open_dashboard(self, user):
        log_login(user.username)
        self._dashboard = DashboardWindow(user=user)
        show_window(self._dashboard)
        self.close()
