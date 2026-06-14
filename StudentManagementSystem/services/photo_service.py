"""
Student photo service layer.

Phase 26: Upload, change, and preview student photos with dictionary caching.
Photo files are stored on disk; SQLite stores the mapping from student to file path.
"""

import os
import shutil
import sqlite3

from database.db import (
    STUDENT_PHOTOS_DIR,
    close_connection,
    ensure_student_photos_dir,
    get_connection,
)
from exceptions import DatabaseError
from services.student_service import get_student_by_id

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp"}
FILE_DIALOG_FILTER = "Image Files (*.png *.jpg *.jpeg *.gif *.bmp);;All Files (*)"

# Photo mapping cache: student_db_id -> absolute photo file path (O(1) lookup)
photo_cache = {}


def refresh_photo_cache():
    """
    Reload the photo mapping dictionary from the database.

    Returns:
        The updated photo_cache dictionary.
    """
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT student_db_id, photo_path
            FROM student_photos
            ORDER BY student_db_id ASC
            """
        )
        rows = cursor.fetchall()
    except sqlite3.Error as error:
        raise DatabaseError("Unable to load student photo mappings.") from error
    finally:
        close_connection(connection)

    photo_cache.clear()
    for row in rows:
        photo_path = row["photo_path"]
        if photo_path and os.path.isfile(photo_path):
            photo_cache[row["student_db_id"]] = photo_path

    return photo_cache


def _ensure_cache_loaded():
    if not photo_cache:
        refresh_photo_cache()


def get_photo_path(student_db_id):
    """
    Return the cached photo path for a student using dictionary lookup.

    Args:
        student_db_id: Integer primary key from the students table.

    Returns:
        Absolute file path if a photo exists, otherwise None.
    """
    _ensure_cache_loaded()
    return photo_cache.get(student_db_id)


def has_photo(student_db_id):
    """Return True if the student already has a stored photo."""
    return get_photo_path(student_db_id) is not None


def _validate_image_source(source_path):
    if not source_path or not os.path.isfile(source_path):
        raise ValueError("Please select a valid image file.")

    extension = os.path.splitext(source_path)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported image format. Allowed formats: PNG, JPG, JPEG, GIF, BMP."
        )


def _build_storage_path(student_db_id, student_id, source_path):
    ensure_student_photos_dir()
    extension = os.path.splitext(source_path)[1].lower()
    safe_student_id = "".join(
        character if character.isalnum() or character in ("-", "_") else "_"
        for character in student_id
    )
    filename = f"{student_db_id}_{safe_student_id}{extension}"
    return os.path.join(STUDENT_PHOTOS_DIR, filename)


def _remove_file_if_exists(file_path):
    if file_path and os.path.isfile(file_path):
        os.remove(file_path)


def _save_photo_record(student_db_id, destination_path, original_filename):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO student_photos (student_db_id, photo_path, original_filename)
            VALUES (?, ?, ?)
            ON CONFLICT(student_db_id) DO UPDATE SET
                photo_path = excluded.photo_path,
                original_filename = excluded.original_filename
            """,
            (student_db_id, destination_path, original_filename),
        )
        connection.commit()
    except sqlite3.Error as error:
        raise DatabaseError("Unable to save the student photo record.") from error
    finally:
        close_connection(connection)

    photo_cache[student_db_id] = destination_path
    return destination_path


def _store_photo(student_db_id, source_path, replace_existing):
    student = get_student_by_id(student_db_id)
    if student is None:
        raise ValueError("The selected student record was not found.")

    _validate_image_source(source_path)

    if replace_existing:
        if not has_photo(student_db_id):
            raise ValueError("No photo found for this student. Upload a photo first.")
        previous_path = get_photo_path(student_db_id)
    else:
        if has_photo(student_db_id):
            raise ValueError(
                "This student already has a photo. Use Change Photo to replace it."
            )
        previous_path = None

    destination_path = _build_storage_path(
        student_db_id,
        student.student_id,
        source_path,
    )

    try:
        shutil.copy2(source_path, destination_path)
        saved_path = _save_photo_record(
            student_db_id,
            destination_path,
            os.path.basename(source_path),
        )
    except OSError as error:
        _remove_file_if_exists(destination_path)
        raise ValueError("Unable to copy the selected photo file.") from error
    except DatabaseError:
        _remove_file_if_exists(destination_path)
        raise

    if previous_path and previous_path != saved_path:
        _remove_file_if_exists(previous_path)

    return saved_path


def upload_photo(student_db_id, source_path):
    """
    Upload a photo for a student who does not yet have one.

    Storage strategy:
    - Copy the selected file into data/student_photos/
    - Persist the mapping in the student_photos table
    - Update photo_cache for fast preview lookup
    """
    return _store_photo(student_db_id, source_path, replace_existing=False)


def change_photo(student_db_id, source_path):
    """
    Replace an existing student photo with a new image file.

    The previous file is removed from disk after the new photo is saved.
    """
    return _store_photo(student_db_id, source_path, replace_existing=True)


def delete_student_photo(student_db_id):
    """
    Remove a student's photo file, database mapping, and cache entry.

    Returns:
        True if a photo was deleted, False if none existed.
    """
    photo_path = get_photo_path(student_db_id)

    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM student_photos WHERE student_db_id = ?",
            (student_db_id,),
        )
        connection.commit()
        deleted = cursor.rowcount > 0
    except sqlite3.Error as error:
        raise DatabaseError("Unable to delete the student photo record.") from error
    finally:
        close_connection(connection)

    photo_cache.pop(student_db_id, None)
    if photo_path:
        _remove_file_if_exists(photo_path)

    return deleted
