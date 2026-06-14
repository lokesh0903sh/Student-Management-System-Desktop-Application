"""
SQLite database module for Student Management System.

Phase 4: Connection helper and automatic schema creation.
"""

import os
import sqlite3

# Database file path (created in project root on first use)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "students.db")

CREATE_STUDENTS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT UNIQUE,
    name TEXT,
    email TEXT,
    phone TEXT,
    course TEXT,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    deleted_at TEXT
)
"""

CREATE_ATTENDANCE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_db_id INTEGER NOT NULL,
    student_id TEXT NOT NULL,
    student_name TEXT NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL,
    UNIQUE(student_db_id, attendance_date)
)
"""

CREATE_MARKS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_db_id INTEGER NOT NULL,
    student_id TEXT NOT NULL,
    student_name TEXT NOT NULL,
    subject TEXT NOT NULL,
    marks REAL NOT NULL,
    max_marks INTEGER NOT NULL DEFAULT 100,
    UNIQUE(student_db_id, subject)
)
"""

CREATE_COURSES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT UNIQUE NOT NULL,
    course_name TEXT NOT NULL,
    description TEXT
)
"""

CREATE_STUDENT_PHOTOS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS student_photos (
    student_db_id INTEGER PRIMARY KEY,
    photo_path TEXT NOT NULL,
    original_filename TEXT
)
"""

CREATE_USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
"""

CREATE_ROLES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
"""

CREATE_PERMISSIONS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    code TEXT UNIQUE NOT NULL
)
"""

CREATE_USER_ROLES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS user_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    UNIQUE(user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (role_id) REFERENCES roles(id)
)
"""

CREATE_AUDIT_LOGS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    action TEXT NOT NULL,
    field_name TEXT,
    old_value TEXT,
    new_value TEXT,
    entity_type TEXT,
    entity_id TEXT,
    timestamp TEXT NOT NULL
)
"""

RBAC_SEED_USERS = (
    ("admin", "admin123", "Admin"),
    ("teacher", "teacher123", "Teacher"),
    ("staff", "staff123", "Staff"),
)

RBAC_SEED_PERMISSIONS = (
    ("Full Access", "full_access"),
    ("Attendance", "attendance"),
    ("Marks", "marks"),
    ("Reports", "reports"),
    ("Student CRUD", "student_crud"),
    ("Search", "search"),
)

STUDENT_PHOTOS_DIR = os.path.join(BASE_DIR, "data", "student_photos")


def get_connection():
    """
    Open and return a new SQLite database connection.

    Ensures the database file and students table exist before returning.
    """
    _initialize_database()
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _initialize_database():
    """Create students.db and the students table if they do not exist."""
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        cursor.execute(CREATE_STUDENTS_TABLE_SQL)
        _migrate_students_soft_delete_columns(cursor)
        cursor.execute(CREATE_ATTENDANCE_TABLE_SQL)
        cursor.execute(CREATE_MARKS_TABLE_SQL)
        cursor.execute(CREATE_COURSES_TABLE_SQL)
        cursor.execute(CREATE_STUDENT_PHOTOS_TABLE_SQL)
        cursor.execute(CREATE_USERS_TABLE_SQL)
        cursor.execute(CREATE_ROLES_TABLE_SQL)
        cursor.execute(CREATE_PERMISSIONS_TABLE_SQL)
        cursor.execute(CREATE_USER_ROLES_TABLE_SQL)
        cursor.execute(CREATE_AUDIT_LOGS_TABLE_SQL)
        _seed_rbac_data(cursor)
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_attendance_date "
            "ON attendance(attendance_date)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_attendance_student_db_id "
            "ON attendance(student_db_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_marks_student_id ON marks(student_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_students_course ON students(course)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_students_is_deleted "
            "ON students(is_deleted)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp "
            "ON audit_logs(timestamp)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_audit_logs_entity "
            "ON audit_logs(entity_type, entity_id)"
        )
        connection.commit()
    finally:
        connection.close()


def _migrate_students_soft_delete_columns(cursor):
    """Phase 52: Add soft-delete columns to existing student tables."""
    cursor.execute("PRAGMA table_info(students)")
    columns = {row[1] for row in cursor.fetchall()}

    if "is_deleted" not in columns:
        cursor.execute(
            "ALTER TABLE students ADD COLUMN is_deleted INTEGER NOT NULL DEFAULT 0"
        )

    if "deleted_at" not in columns:
        cursor.execute("ALTER TABLE students ADD COLUMN deleted_at TEXT")


def _seed_rbac_data(cursor):
    """Insert default roles, permissions, demo users, and user_roles if missing."""
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        return

    for role_name in ("Admin", "Teacher", "Staff"):
        cursor.execute(
            "INSERT OR IGNORE INTO roles (name) VALUES (?)",
            (role_name,),
        )

    for perm_name, perm_code in RBAC_SEED_PERMISSIONS:
        cursor.execute(
            "INSERT OR IGNORE INTO permissions (name, code) VALUES (?, ?)",
            (perm_name, perm_code),
        )

    for username, password, role_name in RBAC_SEED_USERS:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password),
        )
        user_id = cursor.lastrowid
        cursor.execute("SELECT id FROM roles WHERE name = ?", (role_name,))
        role_row = cursor.fetchone()
        if role_row is not None:
            cursor.execute(
                "INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)",
                (user_id, role_row[0]),
            )


def ensure_student_photos_dir():
    """Create the on-disk folder used for stored student photo files."""
    os.makedirs(STUDENT_PHOTOS_DIR, exist_ok=True)


def close_connection(connection):
    """Safely close a database connection."""
    if connection is not None:
        connection.close()
