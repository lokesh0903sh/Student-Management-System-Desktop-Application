"""
Application logging utility.

Phase 40: Centralized logging to logs/application.log using the stdlib logging
framework. Provides reusable helpers for startup, auth, CRUD, and error events.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

from database.db import BASE_DIR

LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "application.log")
LOGGER_NAME = "student_management"

DEFAULT_MAX_BYTES = 5 * 1024 * 1024
DEFAULT_BACKUP_COUNT = 3

_logger = None


def _ensure_log_dir():
    os.makedirs(LOG_DIR, exist_ok=True)


def setup_application_logger(name=LOGGER_NAME, level=logging.DEBUG):
    """
    Configure and return the shared application logger.

    Uses a rotating file handler so logs/application.log does not grow without
    bound. Safe to call multiple times — handlers are attached only once.
    """
    global _logger

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    _ensure_log_dir()
    logger.setLevel(level)
    logger.propagate = False

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=DEFAULT_MAX_BYTES,
        backupCount=DEFAULT_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    logger.addHandler(file_handler)

    _logger = logger
    return logger


def get_logger(name=LOGGER_NAME):
    """Return the configured application logger."""
    return setup_application_logger(name)


def _current_username():
    try:
        from services.auth_session import get_current_user

        user = get_current_user()
        if user is not None:
            return user.username
    except Exception:
        pass
    return "system"


class AppLogger:
    """Reusable facade for structured application log messages."""

    def __init__(self, logger=None):
        self._logger = logger or get_logger()

    def startup(self, message="Application startup completed"):
        self._logger.info(message)

    def login(self, username, success=True):
        if success:
            self._logger.info("Login successful | user=%s", username)
        else:
            self._logger.warning("Login failed | user=%s", username)

    def logout(self, username=None):
        actor = username or _current_username()
        self._logger.info("Logout | user=%s", actor)

    def student_created(self, student):
        self._logger.info(
            "Student created | actor=%s | student_id=%s | name=%s",
            _current_username(),
            student.student_id,
            student.name,
        )

    def student_updated(self, student):
        self._logger.info(
            "Student updated | actor=%s | student_id=%s | name=%s",
            _current_username(),
            student.student_id,
            student.name,
        )

    def student_deleted(self, student):
        self._logger.info(
            "Student deleted | actor=%s | student_id=%s | name=%s",
            _current_username(),
            student.student_id,
            student.name,
        )

    def attendance_marked(self, student_id, attendance_date, status):
        self._logger.info(
            "Attendance marked | actor=%s | student_id=%s | date=%s | status=%s",
            _current_username(),
            student_id,
            attendance_date,
            status,
        )

    def marks_added(self, student_id, subject, marks, max_marks):
        self._logger.info(
            "Marks added | actor=%s | student_id=%s | subject=%s | marks=%s/%s",
            _current_username(),
            student_id,
            subject,
            marks,
            max_marks,
        )

    def marks_updated(self, mark_id, subject, marks, max_marks):
        self._logger.info(
            "Marks updated | actor=%s | mark_id=%s | subject=%s | marks=%s/%s",
            _current_username(),
            mark_id,
            subject,
            marks,
            max_marks,
        )

    def marks_deleted(self, mark_id):
        self._logger.info(
            "Marks deleted | actor=%s | mark_id=%s",
            _current_username(),
            mark_id,
        )

    def database_operation(self, message):
        self._logger.debug("Database operation | %s", message)

    def error(self, message, exc_info=None):
        self._logger.error(message, exc_info=exc_info)

    def warning(self, message):
        self._logger.warning(message)

    def debug(self, message):
        self._logger.debug(message)


_app_logger = None


def get_app_logger():
    """Return the shared AppLogger facade instance."""
    global _app_logger
    if _app_logger is None:
        _app_logger = AppLogger()
    return _app_logger


def log_startup(message="Application startup completed"):
    get_app_logger().startup(message)


def log_login(username, success=True):
    get_app_logger().login(username, success=success)


def log_logout(username=None):
    get_app_logger().logout(username)


def log_student_created(student):
    get_app_logger().student_created(student)


def log_student_updated(student):
    get_app_logger().student_updated(student)


def log_student_deleted(student):
    get_app_logger().student_deleted(student)


def log_attendance_marked(student_id, attendance_date, status):
    get_app_logger().attendance_marked(student_id, attendance_date, status)


def log_marks_added(student_id, subject, marks, max_marks):
    get_app_logger().marks_added(student_id, subject, marks, max_marks)


def log_marks_updated(mark_id, subject, marks, max_marks):
    get_app_logger().marks_updated(mark_id, subject, marks, max_marks)


def log_marks_deleted(mark_id):
    get_app_logger().marks_deleted(mark_id)


def log_database_operation(message):
    get_app_logger().database_operation(message)


def log_error(message, exc_info=None):
    get_app_logger().error(message, exc_info=exc_info)


def log_warning(message):
    get_app_logger().warning(message)
