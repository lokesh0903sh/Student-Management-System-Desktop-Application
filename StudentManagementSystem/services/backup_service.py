"""
Backup and restore service layer.

Phase 31: SQLite database backup and recovery with a FIFO backup_queue
for ordered operation tracking.
"""

import os
import shutil
import sqlite3
from collections import deque
from datetime import datetime

from database.db import DATABASE_PATH
from exceptions import BackupRestoreError

OPERATION_BACKUP = "backup"
OPERATION_RESTORE = "restore"
OPERATION_PRE_RESTORE = "pre_restore_snapshot"

# FIFO queue of backup and restore operation records
backup_queue = deque(maxlen=100)


def get_backups_dir():
    """Return the configured backup directory from application configuration."""
    from services.config_service import get_backup_path, load_config

    load_config()
    return get_backup_path()


def ensure_backups_dir():
    """Create the configured folder for database backup files."""
    os.makedirs(get_backups_dir(), exist_ok=True)


def _create_queue_record(operation, source_path, destination_path, status, message=""):
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "operation": operation,
        "source_path": source_path,
        "destination_path": destination_path,
        "status": status,
        "message": message,
    }


def _enqueue_operation(operation, source_path, destination_path, status, message=""):
    """Append an operation record to the FIFO backup queue."""
    record = _create_queue_record(
        operation,
        source_path,
        destination_path,
        status,
        message,
    )
    backup_queue.append(record)
    return record


def get_backup_queue_items():
    """Return backup and restore operations in FIFO queue order."""
    return list(backup_queue)


def get_backup_queue_size():
    """Return the number of queued operation records."""
    return len(backup_queue)


def _validate_database_file(database_path):
    if not database_path or not os.path.isfile(database_path):
        raise BackupRestoreError("Database file not found.")

    connection = None
    try:
        connection = sqlite3.connect(database_path)
        connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='students'"
        ).fetchone()
    except sqlite3.Error as error:
        raise BackupRestoreError("The selected file is not a valid SQLite backup.") from error
    finally:
        if connection is not None:
            connection.close()


def build_default_backup_path():
    """Build a timestamped backup path inside data/backups."""
    ensure_backups_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(get_backups_dir(), f"students_backup_{timestamp}.db")


def build_pre_restore_snapshot_path():
    """Build a timestamped safety snapshot path before database restore."""
    ensure_backups_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(get_backups_dir(), f"pre_restore_snapshot_{timestamp}.db")


def _normalize_backup_path(file_path, default_filename):
    if not file_path or not str(file_path).strip():
        raise BackupRestoreError("Please choose a destination for the database backup.")

    normalized_path = os.path.abspath(str(file_path).strip())
    if os.path.isdir(normalized_path):
        normalized_path = os.path.join(normalized_path, default_filename)

    if not normalized_path.lower().endswith(".db"):
        normalized_path = f"{normalized_path}.db"

    parent_dir = os.path.dirname(normalized_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    return normalized_path


def _refresh_all_caches():
    """Reload in-memory caches after a database restore."""
    from services.advanced_search_service import invalidate_search_cache
    from services.attendance_service import refresh_student_cache
    from services.course_service import refresh_course_students
    from services.duplicate_detection_service import refresh_duplicate_sets
    from services.marks_service import refresh_marks_cache
    from services.photo_service import refresh_photo_cache

    invalidate_search_cache()
    refresh_duplicate_sets()
    refresh_marks_cache()
    refresh_student_cache()
    refresh_photo_cache()
    refresh_course_students()
    from services.performance_service import invalidate_performance_caches

    invalidate_performance_caches()


def backup_database(destination_path=None):
    """
    Backup the SQLite database using the backup workflow:

    1. Validate the live database file
    2. Enqueue a pending backup operation in backup_queue
    3. Copy students.db to the backup destination
    4. Mark the queue record as completed
    """
    _validate_database_file(DATABASE_PATH)

    destination = _normalize_backup_path(
        destination_path or build_default_backup_path(),
        "students_backup.db",
    )

    queue_record = _enqueue_operation(
        OPERATION_BACKUP,
        DATABASE_PATH,
        destination,
        status="pending",
        message="Database backup started.",
    )

    try:
        shutil.copy2(DATABASE_PATH, destination)
    except OSError as error:
        queue_record["status"] = "failed"
        queue_record["message"] = "Database backup failed."
        raise BackupRestoreError("Unable to create the database backup file.") from error

    queue_record["status"] = "completed"
    queue_record["message"] = "Database backup completed successfully."
    return destination


def restore_database(source_path):
    """
    Restore the SQLite database using the recovery workflow:

    1. Validate the selected backup file
    2. Create a pre-restore safety snapshot
    3. Enqueue restore operation in backup_queue
    4. Replace the live database with the backup copy
    5. Refresh application caches from the restored database
    """
    if not source_path or not str(source_path).strip():
        raise BackupRestoreError("Please select a backup file to restore.")

    source = os.path.abspath(str(source_path).strip())
    _validate_database_file(source)

    queue_record = _enqueue_operation(
        OPERATION_RESTORE,
        source,
        DATABASE_PATH,
        status="pending",
        message="Database restore started.",
    )

    try:
        pre_restore_path = backup_database(build_pre_restore_snapshot_path())
        _enqueue_operation(
            OPERATION_PRE_RESTORE,
            DATABASE_PATH,
            pre_restore_path,
            status="completed",
            message="Automatic safety snapshot created before restore.",
        )
        shutil.copy2(source, DATABASE_PATH)
        _validate_database_file(DATABASE_PATH)
        _refresh_all_caches()
    except BackupRestoreError:
        queue_record["status"] = "failed"
        queue_record["message"] = "Database restore failed."
        raise
    except OSError as error:
        queue_record["status"] = "failed"
        queue_record["message"] = "Database restore failed."
        raise BackupRestoreError("Unable to restore the database file.") from error

    queue_record["status"] = "completed"
    queue_record["message"] = "Database restore completed successfully."
    return DATABASE_PATH


def list_available_backups():
    """Return available .db backup files sorted by newest first."""
    ensure_backups_dir()
    backup_files = []

    backup_dir = get_backups_dir()
    for filename in os.listdir(backup_dir):
        if not filename.lower().endswith(".db"):
            continue
        full_path = os.path.join(backup_dir, filename)
        if os.path.isfile(full_path):
            backup_files.append(full_path)

    backup_files.sort(key=os.path.getmtime, reverse=True)
    return backup_files
