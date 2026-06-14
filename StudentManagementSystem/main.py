import sys

from PySide2.QtWidgets import QApplication

from screens.login import LoginWindow
from screens.ui_styles import show_window
from services.container import init_container
from services.settings_service import load_app_settings
from services.theme_service import apply_theme, load_theme_settings
from utils.app_logger import log_startup, setup_application_logger


def main():
    setup_application_logger()
    app = QApplication(sys.argv)
    init_container()
    load_app_settings()
    load_theme_settings()
    apply_theme(app)
    log_startup("Student Management System started")

    login_window = LoginWindow()
    show_window(login_window)

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
