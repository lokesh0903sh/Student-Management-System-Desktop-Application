"""
Marks repository.

Phase 37: All SQLite access for marks records.
"""

import sqlite3

from models.marks import Mark
from repositories.base_repository import run_query

_MARKS_COLUMNS = (
    "id, student_db_id, student_id, student_name, subject, marks, max_marks"
)


def _row_to_mark(row):
    return Mark.from_dict(dict(row))


class MarksRepository:
    """Persists and loads Mark entities from SQLite."""

    def insert(
        self,
        student_db_id,
        student_id,
        student_name,
        subject,
        marks,
        max_marks,
    ):
        """Insert a marks record and return the saved Mark."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO marks (
                    student_db_id, student_id, student_name, subject, marks, max_marks
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    student_db_id,
                    student_id,
                    student_name,
                    subject,
                    marks,
                    max_marks,
                ),
            )
            connection.commit()
            return Mark(
                id=cursor.lastrowid,
                student_db_id=student_db_id,
                student_id=student_id,
                student_name=student_name,
                subject=subject,
                marks=marks,
                max_marks=max_marks,
            )

        return run_query(operation, "Unable to add marks.")
    def update(self, mark_id, subject, marks, max_marks):
        """Update an existing marks record. Returns True if updated."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE marks
                SET subject = ?, marks = ?, max_marks = ?
                WHERE id = ?
                """,
                (subject, marks, max_marks, mark_id),
            )
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to update marks.")
    def delete(self, mark_id):
        """Delete a marks record. Returns True if deleted."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute("DELETE FROM marks WHERE id = ?", (mark_id,))
            connection.commit()
            return cursor.rowcount > 0

        return run_query(operation, "Unable to delete marks.")

    def find_all(self):
        """Return all marks ordered by student ID and subject."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_MARKS_COLUMNS}
                FROM marks
                ORDER BY student_id ASC, subject ASC
                """
            )
            return [_row_to_mark(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load marks records.")

    def find_by_id(self, mark_id):
        """Return one marks record by primary key or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_MARKS_COLUMNS}
                FROM marks
                WHERE id = ?
                """,
                (mark_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return _row_to_mark(row)

        return run_query(operation, "Unable to load the selected marks record.")

    def find_grade_source_rows(self):
        """Return student_id, marks, and max_marks rows for grade calculation."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT student_id, marks, max_marks
                FROM marks
                ORDER BY student_id ASC, subject ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load marks grade data.")

    def find_percentage_source_rows(self):
        """Return marks and max_marks rows for average percentage analytics."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT marks, max_marks
                FROM marks
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(
            operation,
            "Unable to load marks analytics data.",
        )

    def find_all_as_dicts(self):
        """Return all marks rows as plain dictionaries for reporting."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_MARKS_COLUMNS}
                FROM marks
                ORDER BY student_id ASC, subject ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load marks report rows.")
