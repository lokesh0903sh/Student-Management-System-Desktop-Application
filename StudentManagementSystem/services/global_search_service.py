"""
Global search service layer.

Phase 55: Single-query search across students, attendance, marks, and courses
using an in-memory search index built from repository data.
"""

from models.global_search_result import (
    ENTITY_ATTENDANCE,
    ENTITY_COURSE,
    ENTITY_MARKS,
    ENTITY_STUDENT,
    GlobalSearchResult,
)


class GlobalSearchService:
    """
    Cross-module search with a unified in-memory index.

    The index is rebuilt from repositories before each search so results stay
    aligned with the latest database state.
    """

    DEFAULT_LIMIT = 200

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
        self._search_index = []

    @staticmethod
    def _normalize(value):
        return (value or "").strip().lower()

    def invalidate_index(self):
        """Clear the cached search index after data changes."""
        self._search_index.clear()

    def _build_student_entries(self):
        entries = []
        for student in self._student_repository.find_all():
            search_text = " ".join(
                [
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    student.course,
                ]
            )
            entries.append(
                {
                    "entity_type": ENTITY_STUDENT,
                    "record_id": student.id,
                    "search_text": self._normalize(search_text),
                    "title": f"{student.name} ({student.student_id})",
                    "summary": (
                        f"Email: {student.email or '-'} | Phone: {student.phone or '-'} "
                        f"| Course: {student.course or '-'}"
                    ),
                    "reference": student.student_id,
                    "matched_field": "student_id, name, email, phone, course",
                }
            )
        return entries

    def _build_attendance_entries(self):
        entries = []
        for record in self._attendance_repository.find_all():
            search_text = " ".join(
                [
                    record.student_id,
                    record.student_name,
                    record.attendance_date,
                    record.status,
                ]
            )
            entries.append(
                {
                    "entity_type": ENTITY_ATTENDANCE,
                    "record_id": record.id,
                    "search_text": self._normalize(search_text),
                    "title": f"{record.student_name} — {record.attendance_date}",
                    "summary": (
                        f"Student ID: {record.student_id} | Status: {record.status}"
                    ),
                    "reference": record.student_id,
                    "matched_field": "student_id, student_name, date, status",
                }
            )
        return entries

    def _build_marks_entries(self):
        entries = []
        for record in self._marks_repository.find_all():
            search_text = " ".join(
                [
                    record.student_id,
                    record.student_name,
                    record.subject,
                    str(record.marks),
                    str(record.max_marks),
                ]
            )
            entries.append(
                {
                    "entity_type": ENTITY_MARKS,
                    "record_id": record.id,
                    "search_text": self._normalize(search_text),
                    "title": f"{record.student_name} — {record.subject}",
                    "summary": (
                        f"Student ID: {record.student_id} | Marks: {record.marks}/"
                        f"{record.max_marks}"
                    ),
                    "reference": record.student_id,
                    "matched_field": "student_id, student_name, subject, marks",
                }
            )
        return entries

    def _build_course_entries(self):
        entries = []
        for course in self._course_repository.find_all():
            search_text = " ".join(
                [
                    course.course_code,
                    course.course_name,
                    course.description,
                ]
            )
            entries.append(
                {
                    "entity_type": ENTITY_COURSE,
                    "record_id": course.id,
                    "search_text": self._normalize(search_text),
                    "title": f"{course.course_code} — {course.course_name}",
                    "summary": f"Description: {course.description or '-'}",
                    "reference": course.course_code,
                    "matched_field": "course_code, course_name, description",
                }
            )
        return entries

    def refresh_index(self):
        """Build the unified search index from all supported modules."""
        self._search_index = []
        self._search_index.extend(self._build_student_entries())
        self._search_index.extend(self._build_attendance_entries())
        self._search_index.extend(self._build_marks_entries())
        self._search_index.extend(self._build_course_entries())
        return self._search_index

    def _entry_to_result(self, entry):
        return GlobalSearchResult(
            entity_type=entry["entity_type"],
            record_id=entry["record_id"],
            title=entry["title"],
            summary=entry["summary"],
            reference=entry["reference"],
            matched_field=entry["matched_field"],
        )

    def search(self, query, limit=None):
        """
        Search all indexed modules with one query string.

        Args:
            query: Text entered in the global search box.
            limit: Maximum number of matches to return.

        Returns:
            List of GlobalSearchResult instances.
        """
        normalized_query = self._normalize(query)
        if not normalized_query:
            return []

        self.refresh_index()
        max_results = limit or self.DEFAULT_LIMIT
        results = []

        for entry in self._search_index:
            if normalized_query in entry["search_text"]:
                results.append(self._entry_to_result(entry))
                if len(results) >= max_results:
                    break

        return results

    def get_index_stats(self):
        """Return index size metadata grouped by entity type."""
        if not self._search_index:
            self.refresh_index()

        stats = {
            ENTITY_STUDENT: 0,
            ENTITY_ATTENDANCE: 0,
            ENTITY_MARKS: 0,
            ENTITY_COURSE: 0,
        }
        for entry in self._search_index:
            stats[entry["entity_type"]] = stats.get(entry["entity_type"], 0) + 1

        return {
            "total_records": len(self._search_index),
            "by_entity": stats,
        }


def invalidate_global_search_index():
    from services.container import get_container

    return get_container().global_search_service.invalidate_index()


def refresh_global_search_index():
    from services.container import get_container

    return get_container().global_search_service.refresh_index()


def search_global(query, limit=None):
    from services.container import get_container

    return get_container().global_search_service.search(query, limit=limit)


def get_global_search_index_stats():
    from services.container import get_container

    return get_container().global_search_service.get_index_stats()
