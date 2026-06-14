"""
Advanced search service layer.

Phase 24: Dictionary-backed search cache for in-memory filtering.
Phase 37: Cache source data loaded via repositories.
Phase 38: Repositories injected via constructor.
Phase 43: Paginated search results via PaginationService and config.json.
"""

from models.marks import MarksCalculator


class AdvancedSearchService:
    """In-memory student search with grade and attendance indexes."""

    def __init__(
        self,
        student_repository,
        attendance_repository,
        marks_repository,
        pagination_service=None,
    ):
        self._student_repository = student_repository
        self._attendance_repository = attendance_repository
        self._marks_repository = marks_repository
        self._pagination_service = pagination_service
        self.student_search_cache = {}
        self.grade_index = {}
        self.attendance_status_index = {}

    def invalidate_search_cache(self):
        self.student_search_cache.clear()
        self.grade_index.clear()
        self.attendance_status_index.clear()

    @staticmethod
    def _build_student_grades(mark_rows):
        marks_by_student_id = {}
        for row in mark_rows:
            student_id = row["student_id"]
            marks_by_student_id.setdefault(student_id, []).append(
                {
                    "marks": row["marks"],
                    "max_marks": row["max_marks"],
                }
            )

        grades = {}
        for student_id, rows in marks_by_student_id.items():
            class _MarkRow:
                def __init__(self, marks, max_marks):
                    self.marks = float(marks)
                    self.max_marks = max_marks

            records = [_MarkRow(row["marks"], row["max_marks"]) for row in rows]
            summary = MarksCalculator.calculate_summary(records)
            grades[student_id] = summary["grade"]

        return grades

    def refresh_search_cache(self):
        students = self._student_repository.find_all()
        latest_attendance = self._attendance_repository.find_latest_status_by_student()
        student_grades = self._build_student_grades(
            self._marks_repository.find_grade_source_rows()
        )

        self.student_search_cache.clear()
        self.grade_index.clear()
        self.attendance_status_index.clear()

        for student in students:
            entry = {
                "student": student,
                "latest_attendance_status": latest_attendance.get(student.id, ""),
                "grade": student_grades.get(student.student_id, ""),
            }
            self.student_search_cache[student.id] = entry

            grade = entry["grade"]
            if grade:
                self.grade_index.setdefault(grade, set()).add(student.id)

            status = entry["latest_attendance_status"]
            if status:
                self.attendance_status_index.setdefault(status, set()).add(student.id)

        return self.student_search_cache

    def _ensure_cache_loaded(self):
        if not self.student_search_cache:
            self.refresh_search_cache()

    @staticmethod
    def _normalize(value):
        return (value or "").strip().lower()

    @staticmethod
    def _has_active_criteria(
        student_id="", name="", course="", attendance_status="", grade=""
    ):
        return any(
            [
                student_id.strip(),
                name.strip(),
                course.strip(),
                attendance_status.strip(),
                grade.strip(),
            ]
        )

    def advanced_search(
        self,
        student_id="",
        name="",
        course="",
        attendance_status="",
        grade="",
    ):
        self._ensure_cache_loaded()

        normalized_student_id = self._normalize(student_id)
        normalized_name = self._normalize(name)
        normalized_course = self._normalize(course)
        attendance_filter = attendance_status.strip()
        grade_filter = grade.strip()

        candidate_ids = None
        if grade_filter:
            candidate_ids = set(self.grade_index.get(grade_filter, set()))
        if attendance_filter:
            status_ids = set(self.attendance_status_index.get(attendance_filter, set()))
            if candidate_ids is None:
                candidate_ids = status_ids
            else:
                candidate_ids &= status_ids

        results = []
        for entry in self.student_search_cache.values():
            student = entry["student"]

            if candidate_ids is not None and student.id not in candidate_ids:
                continue

            if normalized_student_id and normalized_student_id not in self._normalize(
                student.student_id
            ):
                continue

            if normalized_name and normalized_name not in self._normalize(student.name):
                continue

            if normalized_course and normalized_course not in self._normalize(
                student.course
            ):
                continue

            results.append(entry)

        results.sort(key=lambda entry: entry["student"].id)
        return results

    def get_all_search_entries(self):
        self._ensure_cache_loaded()
        return sorted(
            self.student_search_cache.values(),
            key=lambda entry: entry["student"].id,
        )

    def search_students_by_id_or_name(self, search_term):
        self._ensure_cache_loaded()
        normalized_term = self._normalize(search_term)
        if not normalized_term:
            return [entry["student"] for entry in self.get_all_search_entries()]

        results = []
        for entry in self.student_search_cache.values():
            student = entry["student"]
            if normalized_term in self._normalize(
                student.student_id
            ) or normalized_term in self._normalize(student.name):
                results.append(entry)

        results.sort(key=lambda entry: entry["student"].id)
        return [entry["student"] for entry in results]

    def search_students_advanced(
        self,
        student_id="",
        name="",
        course="",
        attendance_status="",
        grade="",
    ):
        if not self._has_active_criteria(
            student_id, name, course, attendance_status, grade
        ):
            return [entry["student"] for entry in self.get_all_search_entries()]

        return [
            entry["student"]
            for entry in self.advanced_search(
                student_id=student_id,
                name=name,
                course=course,
                attendance_status=attendance_status,
                grade=grade,
            )
        ]

    def get_search_entries(
        self,
        student_id="",
        name="",
        course="",
        attendance_status="",
        grade="",
    ):
        if not self._has_active_criteria(
            student_id, name, course, attendance_status, grade
        ):
            return self.get_all_search_entries()

        return self.advanced_search(
            student_id=student_id,
            name=name,
            course=course,
            attendance_status=attendance_status,
            grade=grade,
        )

    def get_search_entries_paginated(
        self,
        page=1,
        page_size=None,
        student_id="",
        name="",
        course="",
        attendance_status="",
        grade="",
    ):
        """
        Return a paginated slice of search cache entries.

        Page size defaults to pagination_size from config.json.
        """
        entries = self.get_search_entries(
            student_id=student_id,
            name=name,
            course=course,
            attendance_status=attendance_status,
            grade=grade,
        )

        if self._pagination_service is None:
            from services.pagination_service import PaginationService

            pagination_service = PaginationService()
        else:
            pagination_service = self._pagination_service

        return pagination_service.paginate(
            entries,
            page=page,
            page_size=page_size,
        )


def invalidate_search_cache():
    from services.container import get_container

    get_container().global_search_service.invalidate_index()
    return get_container().advanced_search_service.invalidate_search_cache()


def refresh_search_cache():
    from services.container import get_container

    return get_container().advanced_search_service.refresh_search_cache()


def advanced_search(
    student_id="",
    name="",
    course="",
    attendance_status="",
    grade="",
):
    from services.container import get_container

    return get_container().advanced_search_service.advanced_search(
        student_id=student_id,
        name=name,
        course=course,
        attendance_status=attendance_status,
        grade=grade,
    )


def get_all_search_entries():
    from services.container import get_container

    return get_container().advanced_search_service.get_all_search_entries()


def search_students_by_id_or_name(search_term):
    from services.container import get_container

    return get_container().advanced_search_service.search_students_by_id_or_name(
        search_term
    )


def search_students_advanced(
    student_id="",
    name="",
    course="",
    attendance_status="",
    grade="",
):
    from services.container import get_container

    return get_container().advanced_search_service.search_students_advanced(
        student_id=student_id,
        name=name,
        course=course,
        attendance_status=attendance_status,
        grade=grade,
    )


def get_search_entries(
    student_id="",
    name="",
    course="",
    attendance_status="",
    grade="",
):
    from services.container import get_container

    return get_container().advanced_search_service.get_search_entries(
        student_id=student_id,
        name=name,
        course=course,
        attendance_status=attendance_status,
        grade=grade,
    )


def get_search_entries_paginated(
    page=1,
    page_size=None,
    student_id="",
    name="",
    course="",
    attendance_status="",
    grade="",
):
    from services.container import get_container

    return get_container().advanced_search_service.get_search_entries_paginated(
        page=page,
        page_size=page_size,
        student_id=student_id,
        name=name,
        course=course,
        attendance_status=attendance_status,
        grade=grade,
    )
