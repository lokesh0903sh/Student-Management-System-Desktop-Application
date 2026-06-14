"""
Student repository.

Phase 37: All SQLite access for student records.
Phase 52: Soft delete and restore via is_deleted / deleted_at columns.
"""

from datetime import datetime

from models.student import Student
from repositories.base_repository import run_query

_STUDENT_COLUMNS = (
    "id, student_id, name, email, phone, course, is_deleted, deleted_at"
)
_ACTIVE_STUDENT_FILTER = "is_deleted = 0"
_DELETED_STUDENT_FILTER = "is_deleted = 1"


def _row_to_student(row):
    return Student.from_dict(dict(row))


class StudentRepository:
    """Persists and loads Student entities from SQLite."""

    def insert(self, student):
        """
        Insert a new student record.

        Returns:
            Student with id populated.
        """

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO students (
                    student_id, name, email, phone, course, is_deleted, deleted_at
                )
                VALUES (?, ?, ?, ?, ?, 0, NULL)
                """,
                (
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    student.course,
                ),
            )
            connection.commit()
            student.id = cursor.lastrowid
            student.is_deleted = False
            student.deleted_at = None
            return student

        return run_query(operation, "Unable to save the student record.")

    def find_all(self):
        """Return active (non-deleted) students ordered by database id."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_STUDENT_COLUMNS}
                FROM students
                WHERE {_ACTIVE_STUDENT_FILTER}
                ORDER BY id ASC
                """
            )
            return [_row_to_student(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load student records.")

    def find_all_deleted(self):
        """Return soft-deleted students ordered by deletion time."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_STUDENT_COLUMNS}
                FROM students
                WHERE {_DELETED_STUDENT_FILTER}
                ORDER BY deleted_at DESC, id DESC
                """
            )
            return [_row_to_student(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load deleted student records.")

    def find_by_id(self, student_db_id, include_deleted=False):
        """Return a student by primary key or None."""

        def operation(connection):
            cursor = connection.cursor()
            if include_deleted:
                query = f"""
                    SELECT {_STUDENT_COLUMNS}
                    FROM students
                    WHERE id = ?
                """
            else:
                query = f"""
                    SELECT {_STUDENT_COLUMNS}
                    FROM students
                    WHERE id = ? AND {_ACTIVE_STUDENT_FILTER}
                """
            cursor.execute(query, (student_db_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return _row_to_student(row)

        return run_query(operation, "Unable to load the selected student record.")

    def update(self, student):
        """Update an existing active student. Returns True if a row was updated."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE students
                SET student_id = ?, name = ?, email = ?, phone = ?, course = ?
                WHERE id = ? AND is_deleted = 0
                """,
                (
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    student.course,
                    student.id,
                ),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to update the student record.")

    def soft_delete(self, student_db_id):
        """Mark a student as deleted without removing the database row."""

        deleted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE students
                SET is_deleted = 1, deleted_at = ?
                WHERE id = ? AND is_deleted = 0
                """,
                (deleted_at, student_db_id),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to delete the student record.")

    def restore(self, student_db_id):
        """Restore a soft-deleted student."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE students
                SET is_deleted = 0, deleted_at = NULL
                WHERE id = ? AND is_deleted = 1
                """,
                (student_db_id,),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to restore the student record.")

    def assign_course(self, student_db_id, course_code):
        """Set the course field for an active student. Returns True if updated."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE students
                SET course = ?
                WHERE id = ? AND is_deleted = 0
                """,
                (course_code, student_db_id),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(
            operation,
            "Unable to assign the course to the student.",
        )

    def update_course_references(self, old_code, new_code):
        """Rename course references on active student records after a course code change."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE students
                SET course = ?
                WHERE course = ? AND is_deleted = 0
                """,
                (new_code, old_code),
            )
            connection.commit()

        run_query(
            operation,
            "Unable to update student course references.",
        )

    def find_duplicate_check_rows(self):
        """Return id, student_id, and email rows for duplicate detection."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT id, student_id, email
                FROM students
                ORDER BY id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load student duplicate data.")

    def find_all_as_dicts(self):
        """Return active student rows as plain dictionaries for reporting."""

        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_STUDENT_COLUMNS}
                FROM students
                WHERE {_ACTIVE_STUDENT_FILTER}
                ORDER BY id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load student report rows.")
