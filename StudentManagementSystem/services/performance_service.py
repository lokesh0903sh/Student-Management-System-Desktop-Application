"""
Performance optimization service layer.

Phase 33: Centralized dictionary, set, and Counter caches.
Phase 37: Database reads delegated to repositories.
Phase 38: Repositories injected via constructor.
"""

from collections import Counter
from datetime import date

from models.attendance import ABSENT, PRESENT


class PerformanceService:
    """Caches students, analytics, and report rows for fast repeated access."""

    def __init__(
        self,
        student_repository,
        attendance_repository,
        marks_repository,
        course_repository,
    ):
        self._student_repository = student_repository
        self._attendance_repository = attendance_repository
        self._marks_repository = marks_repository
        self._course_repository = course_repository

        self.student_by_db_id = {}
        self.student_by_business_id = {}
        self.course_name_set = set()
        self.student_list_cache = []
        self.analytics_counter_cache = {}
        self.report_data_cache = {
            "students_rows": [],
            "attendance_rows": [],
            "marks_rows": [],
        }
        self._student_cache_loaded = False
        self._report_cache_loaded = False

    def invalidate_performance_caches(self):
        self.student_by_db_id.clear()
        self.student_by_business_id.clear()
        self.course_name_set.clear()
        self.student_list_cache.clear()
        self.analytics_counter_cache.clear()
        self.report_data_cache["students_rows"] = []
        self.report_data_cache["attendance_rows"] = []
        self.report_data_cache["marks_rows"] = []
        self._student_cache_loaded = False
        self._report_cache_loaded = False

    def refresh_student_cache(self):
        students = self._student_repository.find_all()

        self.student_by_db_id.clear()
        self.student_by_business_id.clear()
        self.course_name_set.clear()
        self.student_list_cache.clear()

        for student in students:
            self.student_list_cache.append(student)
            self.student_by_db_id[student.id] = student
            self.student_by_business_id[student.student_id] = student
            if student.course and student.course.strip():
                self.course_name_set.add(student.course.strip())

        self._student_cache_loaded = True
        return self.student_list_cache

    def _ensure_student_cache_loaded(self):
        if not self._student_cache_loaded:
            self.refresh_student_cache()

    def get_cached_students(self):
        self._ensure_student_cache_loaded()
        return list(self.student_list_cache)

    def get_cached_student_by_db_id(self, student_db_id):
        self._ensure_student_cache_loaded()
        return self.student_by_db_id.get(student_db_id)

    def get_cached_student_by_business_id(self, student_id):
        self._ensure_student_cache_loaded()
        return self.student_by_business_id.get((student_id or "").strip())

    def get_course_name_set(self):
        self._ensure_student_cache_loaded()
        return set(self.course_name_set)

    def get_optimized_dashboard_analytics(self, report_date=None):
        if report_date is None:
            report_date = date.today().isoformat()

        if report_date in self.analytics_counter_cache:
            return self.analytics_counter_cache[report_date]

        self._ensure_student_cache_loaded()

        attendance_statuses = self._attendance_repository.find_statuses_by_date(
            report_date
        )
        marks_rows = self._marks_repository.find_percentage_source_rows()
        total_courses = self._course_repository.count_all()

        attendance_status_counter = Counter(attendance_statuses)
        course_counter = Counter(
            student.course.strip()
            for student in self.student_list_cache
            if student.course and student.course.strip()
        )

        if marks_rows:
            average_marks = round(
                sum(row["marks"] / row["max_marks"] * 100 for row in marks_rows)
                / len(marks_rows),
                2,
            )
        else:
            average_marks = 0.0

        analytics = {
            "report_date": report_date,
            "total_students": len(self.student_list_cache),
            "present_today": attendance_status_counter.get(PRESENT, 0),
            "absent_today": attendance_status_counter.get(ABSENT, 0),
            "total_courses": total_courses,
            "average_marks": average_marks,
            "students_per_course": dict(course_counter),
            "attendance_status_counter": dict(attendance_status_counter),
        }

        self.analytics_counter_cache[report_date] = analytics
        return analytics

    def refresh_report_data_cache(self):
        student_rows = self._student_repository.find_all_as_dicts()
        attendance_rows = self._attendance_repository.find_all_as_dicts()
        marks_rows = []
        for row_dict in self._marks_repository.find_all_as_dicts():
            max_marks = row_dict.get("max_marks") or 0
            if max_marks:
                row_dict["percentage"] = round(row_dict["marks"] / max_marks * 100, 2)
            else:
                row_dict["percentage"] = 0.0
            marks_rows.append(row_dict)

        self.report_data_cache["students_rows"] = student_rows
        self.report_data_cache["attendance_rows"] = attendance_rows
        self.report_data_cache["marks_rows"] = marks_rows
        self._report_cache_loaded = True
        return self.report_data_cache

    def _ensure_report_cache_loaded(self):
        if not self._report_cache_loaded:
            self.refresh_report_data_cache()

    def get_cached_student_report_rows(self):
        self._ensure_report_cache_loaded()
        return list(self.report_data_cache["students_rows"])

    def get_cached_attendance_report_rows(self):
        self._ensure_report_cache_loaded()
        return list(self.report_data_cache["attendance_rows"])

    def get_cached_marks_report_rows(self):
        self._ensure_report_cache_loaded()
        return list(self.report_data_cache["marks_rows"])

    def get_performance_stats(self):
        return {
            "student_cache_loaded": self._student_cache_loaded,
            "student_cache_size": len(self.student_list_cache),
            "unique_courses_cached": len(self.course_name_set),
            "analytics_cache_dates": list(self.analytics_counter_cache.keys()),
            "report_cache_loaded": self._report_cache_loaded,
            "report_student_rows": len(self.report_data_cache["students_rows"]),
            "report_attendance_rows": len(self.report_data_cache["attendance_rows"]),
            "report_marks_rows": len(self.report_data_cache["marks_rows"]),
        }


def invalidate_performance_caches():
    from services.container import get_container

    return get_container().performance_service.invalidate_performance_caches()


def get_cached_students():
    from services.container import get_container

    return get_container().performance_service.get_cached_students()


def get_cached_student_by_db_id(student_db_id):
    from services.container import get_container

    return get_container().performance_service.get_cached_student_by_db_id(student_db_id)


def get_optimized_dashboard_analytics(report_date=None):
    from services.container import get_container

    return get_container().performance_service.get_optimized_dashboard_analytics(
        report_date
    )


def refresh_report_data_cache():
    from services.container import get_container

    return get_container().performance_service.refresh_report_data_cache()


def get_cached_student_report_rows():
    from services.container import get_container

    return get_container().performance_service.get_cached_student_report_rows()


def get_cached_attendance_report_rows():
    from services.container import get_container

    return get_container().performance_service.get_cached_attendance_report_rows()


def get_cached_marks_report_rows():
    from services.container import get_container

    return get_container().performance_service.get_cached_marks_report_rows()


def get_performance_stats():
    from services.container import get_container

    return get_container().performance_service.get_performance_stats()
