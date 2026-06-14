"""
Student service layer.

Phase 6: Business logic for students.
Phase 37: Persistence delegated to StudentRepository.
Phase 38: Dependencies injected via constructor — StudentService(student_repository).
Phase 42: Input validation delegated to StudentValidator.
Phase 44: Field-level audit trail on create, update, and delete.
Phase 52: Soft delete and restore — records retained with is_deleted / deleted_at.
UI screens must call these functions — never SQL directly.
"""

import sqlite3

from exceptions import (
    DatabaseError,
    StudentAlreadyDeletedError,
    StudentNotDeletedError,
    StudentNotFoundError,
)
from utils.app_logger import (
    log_error,
    log_student_created,
    log_student_deleted,
    log_student_updated,
)
from validators.student_validator import StudentValidator


class StudentService:
    """Student business logic with injected repository and cache collaborators."""

    def __init__(
        self,
        student_repository,
        duplicate_detection_service=None,
        performance_service=None,
        advanced_search_service=None,
        student_validator=None,
        audit_service=None,
    ):
        self._student_repository = student_repository
        self._duplicate_detection = duplicate_detection_service
        self._performance_service = performance_service
        self._advanced_search_service = advanced_search_service
        self._student_validator = student_validator or StudentValidator()
        self._audit_service = audit_service

    def _apply_validated_fields(self, student, validated):
        student.student_id = validated["student_id"]
        student.name = validated["name"]
        student.email = validated["email"]
        student.phone = validated["phone"]
        student.course = validated["course"]

    def _invalidate_data_caches(self):
        if self._advanced_search_service is not None:
            self._advanced_search_service.invalidate_search_cache()
        if self._performance_service is not None:
            self._performance_service.invalidate_performance_caches()

    def add_student(self, student):
        validated = self._student_validator.validate_student(student)
        self._apply_validated_fields(student, validated)

        self._duplicate_detection.validate_no_duplicates(
            student.student_id, student.email
        )

        try:
            saved_student = self._student_repository.insert(student)
            self._duplicate_detection.register_student_in_sets(saved_student)
            self._invalidate_data_caches()
            log_student_created(saved_student)
            if self._audit_service is not None:
                self._audit_service.log_student_created(saved_student)
            return saved_student
        except sqlite3.IntegrityError:
            self._duplicate_detection.refresh_duplicate_sets()
            log_error(
                f"Student create failed due to integrity error | student_id={student.student_id}"
            )
            raise

    def get_all_students(self):
        try:
            return self._performance_service.get_cached_students()
        except DatabaseError:
            raise
        except Exception as error:
            log_error("Unable to load student records", exc_info=error)
            raise DatabaseError("Unable to load student records.") from error

    def get_all_students_uncached(self):
        return self._student_repository.find_all()

    def get_student_by_id(self, student_db_id):
        try:
            cached_student = self._performance_service.get_cached_student_by_db_id(
                student_db_id
            )
            if cached_student is not None:
                return cached_student
        except DatabaseError:
            raise

        return self._student_repository.find_by_id(student_db_id)

    def update_student(self, student):
        validated = self._student_validator.validate_student(student)
        self._apply_validated_fields(student, validated)

        existing_student = self.get_student_by_id(student.id)
        if existing_student is None:
            deleted_student = self._student_repository.find_by_id(
                student.id,
                include_deleted=True,
            )
            if deleted_student is not None and deleted_student.is_deleted:
                raise StudentAlreadyDeletedError(
                    student_db_id=student.id,
                    student_id=student.student_id,
                )
            raise StudentNotFoundError(
                student_db_id=student.id,
                student_id=student.student_id,
            )

        self._duplicate_detection.validate_no_duplicates(
            student.student_id,
            student.email,
            exclude_student_db_id=student.id,
        )

        updated = self._student_repository.update(student)
        if updated:
            self._duplicate_detection.update_registered_student(
                existing_student, student
            )
            self._invalidate_data_caches()
            log_student_updated(student)
            if self._audit_service is not None:
                self._audit_service.log_student_updated(existing_student, student)
        return updated

    def delete_student(self, student_db_id):
        """Soft-delete a student — row is retained with is_deleted and deleted_at."""
        existing_student = self._student_repository.find_by_id(
            student_db_id,
            include_deleted=True,
        )
        if existing_student is None:
            raise StudentNotFoundError(student_db_id=student_db_id)
        if existing_student.is_deleted:
            raise StudentAlreadyDeletedError(
                student_db_id=student_db_id,
                student_id=existing_student.student_id,
            )

        deleted = self._student_repository.soft_delete(student_db_id)

        if deleted:
            existing_student.is_deleted = True
            self._invalidate_data_caches()
            log_student_deleted(existing_student)
            if self._audit_service is not None:
                self._audit_service.log_student_deleted(existing_student)
        return deleted

    def restore_student(self, student_db_id):
        """Restore a soft-deleted student back to active status."""
        existing_student = self._student_repository.find_by_id(
            student_db_id,
            include_deleted=True,
        )
        if existing_student is None:
            raise StudentNotFoundError(student_db_id=student_db_id)
        if not existing_student.is_deleted:
            raise StudentNotDeletedError(
                student_db_id=student_db_id,
                student_id=existing_student.student_id,
            )

        self._duplicate_detection.validate_no_duplicates(
            existing_student.student_id,
            existing_student.email,
            exclude_student_db_id=student_db_id,
        )

        restored = self._student_repository.restore(student_db_id)
        if restored:
            existing_student.is_deleted = False
            existing_student.deleted_at = None
            self._duplicate_detection.register_student_in_sets(existing_student)
            self._invalidate_data_caches()
            log_student_updated(existing_student)
            if self._audit_service is not None:
                self._audit_service.log_student_restored(existing_student)
            return self.get_student_by_id(student_db_id)

        raise DatabaseError("Unable to restore the student record.")

    def get_deleted_students(self):
        """Return all soft-deleted students."""
        return self._student_repository.find_all_deleted()

    def get_deleted_students_paginated(self, page=1, page_size=None):
        """Return a paginated list of soft-deleted students."""
        deleted_students = self.get_deleted_students()
        entries = [
            {
                "student": student,
                "latest_attendance_status": "-",
                "grade": "-",
            }
            for student in deleted_students
        ]

        from services.container import get_container

        return get_container().pagination_service.paginate(
            entries,
            page=page,
            page_size=page_size,
        )

    def search_students(self, search_term):
        try:
            return self._advanced_search_service.search_students_by_id_or_name(
                search_term
            )
        except DatabaseError:
            raise


def add_student(student):
    from services.container import get_container

    return get_container().student_service.add_student(student)


def get_all_students():
    from services.container import get_container

    return get_container().student_service.get_all_students()


def get_all_students_uncached():
    from services.container import get_container

    return get_container().student_service.get_all_students_uncached()


def get_student_by_id(student_db_id):
    from services.container import get_container

    return get_container().student_service.get_student_by_id(student_db_id)


def update_student(student):
    from services.container import get_container

    return get_container().student_service.update_student(student)


def delete_student(student_db_id):
    from services.container import get_container

    return get_container().student_service.delete_student(student_db_id)


def restore_student(student_db_id):
    from services.container import get_container

    return get_container().student_service.restore_student(student_db_id)


def get_deleted_students():
    from services.container import get_container

    return get_container().student_service.get_deleted_students()


def get_deleted_students_paginated(page=1, page_size=None):
    from services.container import get_container

    return get_container().student_service.get_deleted_students_paginated(
        page=page,
        page_size=page_size,
    )


def search_students(search_term):
    from services.container import get_container

    return get_container().student_service.search_students(search_term)
