"""
Marks service layer.

Phase 17: Marks CRUD, summary calculations, and in-memory marks cache.
Phase 37: Persistence delegated to MarksRepository.
Phase 38: Dependencies injected via constructor.
Phase 42: Input validation delegated to MarksValidator.
UI screens must call these functions — never SQL directly.
"""

from models.marks import DEFAULT_MAX_MARKS, MarksCalculator
from exceptions import StudentNotFoundError
from utils.app_logger import log_marks_added, log_marks_deleted, log_marks_updated
from validators.marks_validator import MarksValidator


class MarksService:
    """Marks business logic with injected repository and collaborators."""

    def __init__(
        self,
        marks_repository,
        attendance_service=None,
        advanced_search_service=None,
        performance_service=None,
        marks_validator=None,
    ):
        self._marks_repository = marks_repository
        self._attendance_service = attendance_service
        self._advanced_search_service = advanced_search_service
        self._performance_service = performance_service
        self._marks_validator = marks_validator or MarksValidator()
        self.marks_cache = {}

    def _invalidate_related_caches(self):
        self._advanced_search_service.invalidate_search_cache()
        self._performance_service.invalidate_performance_caches()

    def refresh_marks_cache(self):
        self.marks_cache.clear()
        records = self.get_all_marks()
        for record in records:
            self.marks_cache.setdefault(record.student_id, []).append(record)
        return self.marks_cache

    def get_marks_from_cache(self, student_id):
        if not self.marks_cache:
            self.refresh_marks_cache()
        return list(self.marks_cache.get(student_id.strip(), []))

    def get_student_marks_summary(self, student_id):
        records = self.get_marks_from_cache(student_id)
        return MarksCalculator.calculate_summary(records)

    def add_mark(self, student_id, subject, marks, max_marks=DEFAULT_MAX_MARKS):
        validated = self._marks_validator.validate_add(
            student_id, subject, marks, max_marks
        )

        self._attendance_service.refresh_student_cache()
        student = self._attendance_service.lookup_student(validated["student_id"])
        if student is None:
            raise StudentNotFoundError(student_id=validated["student_id"])

        mark = self._marks_repository.insert(
            student.id,
            student.student_id,
            student.name,
            validated["subject"],
            validated["marks"],
            validated["max_marks"],
        )
        self.refresh_marks_cache()
        self._invalidate_related_caches()
        log_marks_added(
            validated["student_id"],
            validated["subject"],
            validated["marks"],
            validated["max_marks"],
        )
        return mark

    def update_mark(self, mark_id, subject, marks, max_marks=DEFAULT_MAX_MARKS):
        self._marks_validator.validate_mark_id(mark_id)
        validated = self._marks_validator.validate_update(subject, marks, max_marks)

        updated = self._marks_repository.update(
            mark_id,
            validated["subject"],
            validated["marks"],
            validated["max_marks"],
        )
        if updated:
            self.refresh_marks_cache()
            self._invalidate_related_caches()
            log_marks_updated(
                mark_id,
                validated["subject"],
                validated["marks"],
                validated["max_marks"],
            )
        return updated

    def delete_mark(self, mark_id):
        self._marks_validator.validate_mark_id(
            mark_id,
            message="Please select a marks record to delete.",
        )
        deleted = self._marks_repository.delete(mark_id)
        if deleted:
            self.refresh_marks_cache()
            self._invalidate_related_caches()
            log_marks_deleted(mark_id)
        return deleted

    def get_all_marks(self):
        return self._marks_repository.find_all()

    def get_mark_by_id(self, mark_id):
        return self._marks_repository.find_by_id(mark_id)


def refresh_marks_cache():
    from services.container import get_container

    return get_container().marks_service.refresh_marks_cache()


def get_marks_from_cache(student_id):
    from services.container import get_container

    return get_container().marks_service.get_marks_from_cache(student_id)


def get_student_marks_summary(student_id):
    from services.container import get_container

    return get_container().marks_service.get_student_marks_summary(student_id)


def add_mark(student_id, subject, marks, max_marks=DEFAULT_MAX_MARKS):
    from services.container import get_container

    return get_container().marks_service.add_mark(
        student_id, subject, marks, max_marks
    )


def update_mark(mark_id, subject, marks, max_marks=DEFAULT_MAX_MARKS):
    from services.container import get_container

    return get_container().marks_service.update_mark(
        mark_id, subject, marks, max_marks
    )


def delete_mark(mark_id):
    from services.container import get_container

    return get_container().marks_service.delete_mark(mark_id)


def get_all_marks():
    from services.container import get_container

    return get_container().marks_service.get_all_marks()


def get_mark_by_id(mark_id):
    from services.container import get_container

    return get_container().marks_service.get_mark_by_id(mark_id)


def __getattr__(name):
    if name == "marks_cache":
        from services.container import get_container

        return get_container().marks_service.marks_cache
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
