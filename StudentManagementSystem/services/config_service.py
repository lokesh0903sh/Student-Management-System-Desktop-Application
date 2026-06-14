"""
Configuration service layer.

Phase 39: Centralized application configuration loaded from config.json.
Configuration-driven design keeps runtime behavior controlled by external
settings instead of hard-coded values scattered across modules.
"""

import json
import os

from database.db import BASE_DIR
from exceptions import SettingsError

CONFIG_DIR = os.path.join(BASE_DIR, "data", "config")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
LEGACY_APP_SETTINGS_FILE = os.path.join(BASE_DIR, "data", "settings", "app_settings.json")
LEGACY_THEME_SETTINGS_FILE = os.path.join(BASE_DIR, "data", "settings", "theme_settings.json")

THEME_MODES = ("light", "dark")
DEFAULT_THEME = "light"
DEFAULT_EXPORT_PATH = os.path.join(BASE_DIR, "data", "exports")
DEFAULT_BACKUP_PATH = os.path.join(BASE_DIR, "data", "backups")
DEFAULT_PAGINATION_SIZE = 25
MIN_PAGINATION_SIZE = 5
MAX_PAGINATION_SIZE = 500
DEFAULT_SESSION_TIMEOUT_MINUTES = 30
MIN_SESSION_TIMEOUT_MINUTES = 5
MAX_SESSION_TIMEOUT_MINUTES = 480
DEFAULT_MAX_FAILED_LOGIN_ATTEMPTS = 5
MIN_FAILED_LOGIN_ATTEMPTS = 3
MAX_FAILED_LOGIN_ATTEMPTS = 20
DEFAULT_LOGIN_LOCKOUT_MINUTES = 15
MIN_LOGIN_LOCKOUT_MINUTES = 1
MAX_LOGIN_LOCKOUT_MINUTES = 120

CONFIG_KEYS = (
    "theme",
    "export_path",
    "backup_path",
    "pagination_size",
    "session_timeout_minutes",
    "max_failed_login_attempts",
    "login_lockout_minutes",
)


class ConfigService:
    """
    Loads, validates, and persists application configuration.

    Example:
        config_service = ConfigService()
        config_service.load()
        export_dir = config_service.get_export_path()
    """

    def __init__(self, config_file_path=None):
        self._config_file = config_file_path or CONFIG_FILE
        self._config = self._build_default_config()

    @staticmethod
    def _build_default_config():
        return {
            "theme": DEFAULT_THEME,
            "export_path": os.path.abspath(DEFAULT_EXPORT_PATH),
            "backup_path": os.path.abspath(DEFAULT_BACKUP_PATH),
            "pagination_size": DEFAULT_PAGINATION_SIZE,
            "session_timeout_minutes": DEFAULT_SESSION_TIMEOUT_MINUTES,
            "max_failed_login_attempts": DEFAULT_MAX_FAILED_LOGIN_ATTEMPTS,
            "login_lockout_minutes": DEFAULT_LOGIN_LOCKOUT_MINUTES,
        }

    def _ensure_config_dir(self):
        config_dir = os.path.dirname(self._config_file)
        os.makedirs(config_dir, exist_ok=True)

    @staticmethod
    def _normalize_directory(path_value, setting_name):
        if not path_value or not str(path_value).strip():
            raise SettingsError(f"{setting_name} cannot be empty.")

        normalized_path = os.path.abspath(str(path_value).strip())
        try:
            os.makedirs(normalized_path, exist_ok=True)
        except OSError as error:
            raise SettingsError(
                f"Unable to create the {setting_name} directory."
            ) from error

        if not os.path.isdir(normalized_path):
            raise SettingsError(
                f"The selected {setting_name} is not a valid directory."
            )

        return normalized_path

    @staticmethod
    def _normalize_pagination_size(value):
        try:
            pagination_size = int(value)
        except (TypeError, ValueError) as error:
            raise SettingsError("Pagination size must be a whole number.") from error

        if pagination_size < MIN_PAGINATION_SIZE or pagination_size > MAX_PAGINATION_SIZE:
            raise SettingsError(
                f"Pagination size must be between {MIN_PAGINATION_SIZE} "
                f"and {MAX_PAGINATION_SIZE}."
            )

        return pagination_size

    @staticmethod
    def _normalize_positive_int(
        value,
        default,
        minimum,
        maximum,
        setting_name,
    ):
        try:
            normalized = int(value)
        except (TypeError, ValueError) as error:
            raise SettingsError(f"{setting_name} must be a whole number.") from error

        if normalized < minimum or normalized > maximum:
            raise SettingsError(
                f"{setting_name} must be between {minimum} and {maximum}."
            )

        return normalized

    def _apply_defaults(self, raw_config):
        theme = raw_config.get("theme", DEFAULT_THEME)
        if theme not in THEME_MODES:
            theme = DEFAULT_THEME

        export_path = raw_config.get("export_path") or DEFAULT_EXPORT_PATH
        backup_path = (
            raw_config.get("backup_path")
            or raw_config.get("backup_location")
            or DEFAULT_BACKUP_PATH
        )
        pagination_size = raw_config.get("pagination_size", DEFAULT_PAGINATION_SIZE)
        session_timeout_minutes = raw_config.get(
            "session_timeout_minutes",
            DEFAULT_SESSION_TIMEOUT_MINUTES,
        )
        max_failed_login_attempts = raw_config.get(
            "max_failed_login_attempts",
            DEFAULT_MAX_FAILED_LOGIN_ATTEMPTS,
        )
        login_lockout_minutes = raw_config.get(
            "login_lockout_minutes",
            DEFAULT_LOGIN_LOCKOUT_MINUTES,
        )

        normalized = {
            "theme": theme,
            "export_path": os.path.abspath(export_path),
            "backup_path": os.path.abspath(backup_path),
            "pagination_size": self._normalize_pagination_size(pagination_size),
            "session_timeout_minutes": self._normalize_positive_int(
                session_timeout_minutes,
                DEFAULT_SESSION_TIMEOUT_MINUTES,
                MIN_SESSION_TIMEOUT_MINUTES,
                MAX_SESSION_TIMEOUT_MINUTES,
                "Session timeout",
            ),
            "max_failed_login_attempts": self._normalize_positive_int(
                max_failed_login_attempts,
                DEFAULT_MAX_FAILED_LOGIN_ATTEMPTS,
                MIN_FAILED_LOGIN_ATTEMPTS,
                MAX_FAILED_LOGIN_ATTEMPTS,
                "Max failed login attempts",
            ),
            "login_lockout_minutes": self._normalize_positive_int(
                login_lockout_minutes,
                DEFAULT_LOGIN_LOCKOUT_MINUTES,
                MIN_LOGIN_LOCKOUT_MINUTES,
                MAX_LOGIN_LOCKOUT_MINUTES,
                "Login lockout duration",
            ),
        }
        return normalized

    def _read_legacy_theme_mode(self):
        if not os.path.isfile(LEGACY_THEME_SETTINGS_FILE):
            return None

        try:
            with open(LEGACY_THEME_SETTINGS_FILE, "r", encoding="utf-8") as settings_file:
                legacy_settings = json.load(settings_file)
        except (OSError, json.JSONDecodeError):
            return None

        mode = legacy_settings.get("mode")
        if mode in THEME_MODES:
            return mode
        return None

    def _read_legacy_app_settings(self):
        if not os.path.isfile(LEGACY_APP_SETTINGS_FILE):
            return None

        try:
            with open(LEGACY_APP_SETTINGS_FILE, "r", encoding="utf-8") as settings_file:
                return json.load(settings_file)
        except (OSError, json.JSONDecodeError):
            return None

    def _migrate_legacy_configuration(self):
        legacy_settings = self._read_legacy_app_settings()
        if legacy_settings is None:
            legacy_theme = self._read_legacy_theme_mode()
            if legacy_theme is not None:
                self._config["theme"] = legacy_theme
            return

        migrated = {
            "theme": legacy_settings.get("theme", self._config["theme"]),
            "export_path": legacy_settings.get("export_path", self._config["export_path"]),
            "backup_path": legacy_settings.get(
                "backup_location",
                legacy_settings.get("backup_path", self._config["backup_path"]),
            ),
            "pagination_size": legacy_settings.get(
                "pagination_size",
                self._config["pagination_size"],
            ),
        }
        self._config.update(self._apply_defaults(migrated))

    def load(self):
        """
        Load configuration from config.json into memory.

        Creates the default config file when missing and migrates legacy
        app_settings.json values when present.

        Returns:
            dict: Normalized configuration dictionary.
        """
        self._ensure_config_dir()

        if not os.path.isfile(self._config_file):
            self._migrate_legacy_configuration()
            self._config = self._apply_defaults(self._config)
            self.save()
            return dict(self._config)

        try:
            with open(self._config_file, "r", encoding="utf-8") as config_file:
                stored_config = json.load(config_file)
        except (OSError, json.JSONDecodeError):
            self._config = self._apply_defaults(self._build_default_config())
            self.save()
            return dict(self._config)

        self._config = self._apply_defaults(stored_config)
        return dict(self._config)

    def save(self):
        """Persist the in-memory configuration to config.json."""
        self._ensure_config_dir()

        try:
            with open(self._config_file, "w", encoding="utf-8") as config_file:
                json.dump(self._config, config_file, indent=2)
        except OSError as error:
            raise SettingsError("Unable to save application configuration.") from error

        return dict(self._config)

    def get_config(self):
        """Return a copy of the active configuration dictionary."""
        return dict(self._config)

    def get_config_file_path(self):
        """Return the absolute path to config.json."""
        return self._config_file

    def get_theme(self):
        theme = self._config.get("theme", DEFAULT_THEME)
        if theme not in THEME_MODES:
            return DEFAULT_THEME
        return theme

    def get_export_path(self):
        return self._config.get("export_path", DEFAULT_EXPORT_PATH)

    def get_backup_path(self):
        return self._config.get("backup_path", DEFAULT_BACKUP_PATH)

    def get_backup_location(self):
        """Backward-compatible alias used by older modules."""
        return self.get_backup_path()

    def get_pagination_size(self):
        return self._config.get("pagination_size", DEFAULT_PAGINATION_SIZE)

    def get_session_timeout_minutes(self):
        return self._config.get("session_timeout_minutes", DEFAULT_SESSION_TIMEOUT_MINUTES)

    def get_max_failed_login_attempts(self):
        return self._config.get(
            "max_failed_login_attempts",
            DEFAULT_MAX_FAILED_LOGIN_ATTEMPTS,
        )

    def get_login_lockout_minutes(self):
        return self._config.get("login_lockout_minutes", DEFAULT_LOGIN_LOCKOUT_MINUTES)

    def set_theme(self, theme):
        if theme not in THEME_MODES:
            raise SettingsError("Theme must be 'light' or 'dark'.")
        self._config["theme"] = theme
        self.save()
        return dict(self._config)

    def set_export_path(self, path_value):
        self._config["export_path"] = self._normalize_directory(path_value, "export path")
        self.save()
        return dict(self._config)

    def set_backup_path(self, path_value):
        self._config["backup_path"] = self._normalize_directory(
            path_value,
            "backup path",
        )
        self.save()
        return dict(self._config)

    def set_pagination_size(self, pagination_size):
        self._config["pagination_size"] = self._normalize_pagination_size(
            pagination_size
        )
        self.save()
        return dict(self._config)

    def update_config(
        self,
        theme=None,
        export_path=None,
        backup_path=None,
        backup_location=None,
        pagination_size=None,
    ):
        """
        Update one or more configuration values and persist them together.

        backup_location is accepted as a legacy alias for backup_path.
        """
        if theme is not None:
            if theme not in THEME_MODES:
                raise SettingsError("Theme must be 'light' or 'dark'.")
            self._config["theme"] = theme

        if export_path is not None:
            self._config["export_path"] = self._normalize_directory(
                export_path,
                "export path",
            )

        selected_backup_path = backup_path if backup_path is not None else backup_location
        if selected_backup_path is not None:
            self._config["backup_path"] = self._normalize_directory(
                selected_backup_path,
                "backup path",
            )

        if pagination_size is not None:
            self._config["pagination_size"] = self._normalize_pagination_size(
                pagination_size
            )

        self.save()
        return dict(self._config)

    def sync_theme_runtime(self):
        """Synchronize theme_service runtime state from configuration."""
        from services.theme_service import theme_settings

        theme_settings["mode"] = self.get_theme()
        return theme_settings


def load_config():
    from services.container import get_container

    return get_container().config_service.load()


def get_config():
    from services.container import get_container

    return get_container().config_service.get_config()


def get_theme():
    from services.container import get_container

    return get_container().config_service.get_theme()


def get_export_path():
    from services.container import get_container

    return get_container().config_service.get_export_path()


def get_backup_path():
    from services.container import get_container

    return get_container().config_service.get_backup_path()


def get_pagination_size():
    from services.container import get_container

    return get_container().config_service.get_pagination_size()


def update_config(
    theme=None,
    export_path=None,
    backup_path=None,
    backup_location=None,
    pagination_size=None,
):
    from services.container import get_container

    return get_container().config_service.update_config(
        theme=theme,
        export_path=export_path,
        backup_path=backup_path,
        backup_location=backup_location,
        pagination_size=pagination_size,
    )
