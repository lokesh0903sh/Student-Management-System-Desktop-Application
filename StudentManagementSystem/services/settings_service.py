"""
Application settings service layer.

Phase 32: Central configuration management using an in-memory app_settings
dictionary persisted to JSON on disk.
Phase 39: Delegates to ConfigService and data/config/config.json.
"""

from services.config_service import (
    DEFAULT_BACKUP_PATH,
    DEFAULT_EXPORT_PATH,
    DEFAULT_PAGINATION_SIZE,
    DEFAULT_THEME,
    THEME_MODES,
)

# Runtime mirror kept for backward compatibility with existing UI code.
app_settings = {
    "theme": DEFAULT_THEME,
    "export_path": DEFAULT_EXPORT_PATH,
    "backup_location": DEFAULT_BACKUP_PATH,
    "pagination_size": DEFAULT_PAGINATION_SIZE,
}


def _sync_app_settings_mirror(config):
    app_settings.clear()
    app_settings.update(
        {
            "theme": config["theme"],
            "export_path": config["export_path"],
            "backup_location": config["backup_path"],
            "pagination_size": config["pagination_size"],
        }
    )
    return app_settings


def load_app_settings():
    """
    Load persistent settings from config.json into app_settings.

    Returns:
        The updated app_settings dictionary.
    """
    from services.container import get_container

    config = get_container().config_service.load()
    return _sync_app_settings_mirror(config)


def save_app_settings():
    """Persist configuration through ConfigService."""
    from services.container import get_container

    config = get_container().config_service.save()
    return _sync_app_settings_mirror(config)


def get_app_settings():
    """Return a copy of the current app_settings dictionary."""
    from services.container import get_container

    config = get_container().config_service.get_config()
    return {
        "theme": config["theme"],
        "export_path": config["export_path"],
        "backup_location": config["backup_path"],
        "pagination_size": config["pagination_size"],
    }


def get_theme_mode():
    from services.container import get_container

    return get_container().config_service.get_theme()


def get_export_path():
    from services.container import get_container

    return get_container().config_service.get_export_path()


def get_backup_location():
    from services.container import get_container

    return get_container().config_service.get_backup_path()


def get_pagination_size():
    from services.container import get_container

    return get_container().config_service.get_pagination_size()


def set_theme_mode(mode):
    from services.container import get_container

    config = get_container().config_service.set_theme(mode)
    return _sync_app_settings_mirror(config)


def set_export_path(path_value):
    from services.container import get_container

    config = get_container().config_service.set_export_path(path_value)
    return _sync_app_settings_mirror(config)


def set_backup_location(path_value):
    from services.container import get_container

    config = get_container().config_service.set_backup_path(path_value)
    return _sync_app_settings_mirror(config)


def set_pagination_size(pagination_size):
    from services.container import get_container

    config = get_container().config_service.set_pagination_size(pagination_size)
    return _sync_app_settings_mirror(config)


def update_app_settings(
    theme=None,
    export_path=None,
    backup_location=None,
    pagination_size=None,
):
    from services.container import get_container

    config = get_container().config_service.update_config(
        theme=theme,
        export_path=export_path,
        backup_location=backup_location,
        pagination_size=pagination_size,
    )
    return _sync_app_settings_mirror(config)


def sync_theme_settings():
    from services.container import get_container

    return get_container().config_service.sync_theme_runtime()
