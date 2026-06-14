"""
Attendance service layer.

Phase 16: Attendance CRUD, search, daily reports, and in-memory student cache.
Phase 37: Persistence delegated to AttendanceRepository.
Phase 38: Dependencies injected via constructor.
Phase 42: Input validation delegated to AttendanceValidator.
UI screens must call these functions — never SQL directly.
"""

from models.attendance import ABSENT, PRESENT
from exceptions import StudentNotFoundError
from utils.app_logger import log_attendance_marked
from validators.attendance_validator import AttendanceValidator


class AttendanceService:
    """Attendance business logic with injected repository and collaborators."""

    def __init__(
        self,
        attendance_repository,
        student_service=None,
        advanced_search_service=None,
        performance_service=None,
        attendance_validator=None,
    ):
        self._attendance_repository = attendance_repository
        self._student_service = student_service
        self._advanced_search_service = advanced_search_service
        self._performance_service = performance_service
        self._attendance_validator = attendance_validator or AttendanceValidator()
        self.student_cache = {}

    def refresh_student_cache(self):
        students = self._student_service.get_all_students()
        self.student_cache.clear()
        for student in students:
            self.student_cache[student.student_id] = student
        return self.student_cache

    def lookup_student(self, student_id):
        if not self.student_cache:
            self.refresh_student_cache()
        return self.student_cache.get(student_id.strip())

    def mark_attendance(self, student_id, attendance_date, status):
        validated = self._attendance_validator.validate_mark_request(
            student_id,
            attendance_date,
            status,
        )

        student = self.lookup_student(validated["student_id"])
        if student is None:
            raise StudentNotFoundError(student_id=validated["student_id"])

        record = self._attendance_repository.upsert(
            student.id,
            student.student_id,
            student.name,
            validated["attendance_date"],
            validated["status"],
        )
        self._advanced_search_service.invalidate_search_cache()
        self._performance_service.invalidate_performance_caches()
        log_attendance_marked(
            student.student_id,
            validated["attendance_date"],
            validated["status"],
        )
        return record

    def get_attendance_history(self):
        return self._attendance_repository.find_all()

    def search_attendance(self, attendance_date=None, student_query=None):
        return self._attendance_repository.search(
            attendance_date=attendance_date,
            student_query=student_query,
        )

    def get_daily_attendance_report(self, attendance_date):
        records = self.search_attendance(attendance_date=attendance_date)
        present_count = sum(1 for record in records if record.status == PRESENT)
        absent_count = sum(1 for record in records if record.status == ABSENT)

        return {
            "date": attendance_date,
            "present": present_count,
            "absent": absent_count,
            "total_marked": len(records),
            "records": records,
        }

    def get_cached_students(self):
        if not self.student_cache:
            self.refresh_student_cache()
        return list(self.student_cache.values())


def refresh_student_cache():
    from services.container import get_container

    return get_container().attendance_service.refresh_student_cache()


def lookup_student(student_id):
    from services.container import get_container

    return get_container().attendance_service.lookup_student(student_id)


def mark_attendance(student_id, attendance_date, status):
    from services.container import get_container

    return get_container().attendance_service.mark_attendance(
        student_id, attendance_date, status
    )


def get_attendance_history():
    from services.container import get_container

    return get_container().attendance_service.get_attendance_history()


def search_attendance(attendance_date=None, student_query=None):
    from services.container import get_container

    return get_container().attendance_service.search_attendance(
        attendance_date=attendance_date,
        student_query=student_query,
    )


def get_daily_attendance_report(attendance_date):
    from services.container import get_container

    return get_container().attendance_service.get_daily_attendance_report(
        attendance_date
    )


def get_cached_students():
    from services.container import get_container

    return get_container().attendance_service.get_cached_students()


def __getattr__(name):
    if name == "student_cache":
        from services.container import get_container

        return get_container().attendance_service.student_cache
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
