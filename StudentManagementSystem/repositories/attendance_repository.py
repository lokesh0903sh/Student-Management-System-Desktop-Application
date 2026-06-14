"""
Attendance repository.

Phase 37: All SQLite access for attendance records.
"""

from models.attendance import Attendance
from repositories.base_repository import run_query

_ATTENDANCE_COLUMNS = (
    "id, student_db_id, student_id, student_name, attendance_date, status"
)


def _row_to_attendance(row):
    return Attendance.from_dict(dict(row))


class AttendanceRepository:
    """Persists and loads Attendance entities from SQLite."""

    def upsert(
        self,
        student_db_id,
        student_id,
        student_name,
        attendance_date,
        status,
    ):
        """
        Insert or update attendance for a student on a given date.

        Returns:
            Attendance instance after save.
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO attendance (
                    student_db_id, student_id, student_name, attendance_date, status
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(student_db_id, attendance_date) DO UPDATE SET
                    status = excluded.status,
                    student_id = excluded.student_id,
                    student_name = excluded.student_name
                """,
                (
                    student_db_id,
                    student_id,
                    student_name,
                    attendance_date,
                    status,
                ),
            )
            connection.commit()

            cursor.execute(
                f"""
                SELECT {_ATTENDANCE_COLUMNS}
                FROM attendance
                WHERE student_db_id = ? AND attendance_date = ?
                """,
                (student_db_id, attendance_date),
            )
            row = cursor.fetchone()
            return _row_to_attendance(row)

        return run_query(operation, "Unable to mark attendance.")

    def find_all(self):
        """Return all attendance records ordered by date and student ID."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_ATTENDANCE_COLUMNS}
                FROM attendance
                ORDER BY attendance_date DESC, student_id ASC
                """
            )
            return [_row_to_attendance(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load attendance history.")

    def search(self, attendance_date=None, student_query=None):
        """Search attendance by optional date and/or student ID or name."""
        def operation(connection):
            cursor = connection.cursor()
            query = f"""
                SELECT {_ATTENDANCE_COLUMNS}
                FROM attendance
                WHERE 1 = 1
            """
            params = []

            if attendance_date:
                query += " AND attendance_date = ?"
                params.append(attendance_date)

            if student_query and student_query.strip():
                pattern = f"%{student_query.strip()}%"
                query += " AND (student_id LIKE ? OR student_name LIKE ?)"
                params.extend([pattern, pattern])

            query += " ORDER BY attendance_date DESC, student_id ASC"
            cursor.execute(query, params)
            return [_row_to_attendance(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to search attendance records.")

    def find_statuses_by_date(self, attendance_date):
        """Return attendance status values for a specific date."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT status
                FROM attendance
                WHERE attendance_date = ?
                """,
                (attendance_date,),
            )
            return [row["status"] for row in cursor.fetchall()]

        return run_query(
            operation,
            "Unable to load attendance statuses for analytics.",
        )

    def find_latest_status_by_student(self):
        """
        Build a map of student_db_id -> most recent attendance status.

        Rows are processed in descending date order so the first seen row wins.
        """
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT student_db_id, status
                FROM attendance
                ORDER BY attendance_date DESC, id DESC
                """
            )
            latest_status = {}
            for row in cursor.fetchall():
                student_db_id = row["student_db_id"]
                if student_db_id not in latest_status:
                    latest_status[student_db_id] = row["status"]
            return latest_status

        return run_query(
            operation,
            "Unable to load latest attendance statuses.",
        )

    def find_all_as_dicts(self):
        """Return all attendance rows as plain dictionaries for reporting."""
        def operation(connection):
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT {_ATTENDANCE_COLUMNS}
                FROM attendance
                ORDER BY attendance_date DESC, student_id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

        return run_query(operation, "Unable to load attendance report rows.")
