"""
Course repository.

Phase 37: All SQLite access for course records.
"""

import sqlite3

from models.course import Course
from repositories.base_repository import run_query

_COURSE_COLUMNS = "id, course_code, course_name, description"


def _row_to_course(row):
    return Course.from_dict(dict(row))


class CourseRepository:
    """Persists and loads Course entities from SQLite."""

    def insert(self, course):
        """Insert a course and return it with id populated."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO courses (course_code, course_name, description)
                VALUES (?, ?, ?)
                """,
                (
                    course.course_code.strip(),
                    course.course_name.strip(),
                    course.description.strip(),
                ),
            )
            connection.commit()
            course.id = cursor.lastrowid
            return course

        return run_query(operation, "Unable to add the course.")
    def update(self, course):
        """
        Update course fields.

        Returns:
            Tuple of (updated: bool, old_course_code: str | None).
            old_course_code is None when the course id was not found.
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT course_code FROM courses WHERE id = ?",
                (course.id,),
            )
            existing = cursor.fetchone()
            if existing is None:
                return False, None

            old_code = existing["course_code"]
            new_code = course.course_code.strip()

            cursor.execute(
                """
                UPDATE courses
                SET course_code = ?, course_name = ?, description = ?
                WHERE id = ?
                """,
                (
                    new_code,
                    course.course_name.strip(),
                    course.description.strip(),
                    course.id,
                ),
            )
            connection.commit()
            return cursor.rowcount > 0, old_code

        return run_query(operation, "Unable to update the course.")
    def delete(self, course_id):
        """
        Delete a course by id.

        Returns:
            course_code if deleted, None if not found.
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                "SELECT course_code FROM courses WHERE id = ?",
                (course_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None

            course_code = row["course_code"]
            cursor.execute("DELETE FROM courses WHERE id = ?", (course_id,))
            connection.commit()
            if cursor.rowcount > 0:
                return course_code
            return None

        return run_query(operation, "Unable to delete the course.")

    def find_all(self):
        """Return all courses ordered by course code."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_COURSE_COLUMNS}
                FROM courses
                ORDER BY course_code ASC
                """
            )
            return [_row_to_course(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load courses.")

    def find_by_id(self, course_id):
        """Return one course by primary key or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_COURSE_COLUMNS}
                FROM courses
                WHERE id = ?
                """,
                (course_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return _row_to_course(row)

        return run_query(operation, "Unable to load the selected course.")

    def find_by_code(self, course_code):
        """Return one course by unique course code or None."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_COURSE_COLUMNS}
                FROM courses
                WHERE course_code = ?
                """,
                (course_code.strip(),),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return _row_to_course(row)

        return run_query(operation, "Unable to load the selected course.")

    def count_all(self):
        """Return the total number of courses."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM courses")
            return cursor.fetchone()["total"]

        return run_query(operation, "Unable to count courses.")
