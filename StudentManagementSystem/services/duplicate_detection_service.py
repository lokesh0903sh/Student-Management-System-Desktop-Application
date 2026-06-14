"""
Duplicate detection service layer.

Phase 23: Prevent duplicate student IDs and email addresses using Python sets.
Phase 37: Loads duplicate source data via StudentRepository.
Phase 38: StudentRepository injected via constructor.
"""

from exceptions import DuplicateStudentError


class DuplicateDetectionService:
    """Tracks duplicate student IDs and emails using in-memory sets."""

    def __init__(self, student_repository):
        self._student_repository = student_repository
        self.existing_student_ids = set()
        self.existing_emails = set()
        self._student_registry = {}
        self._sets_loaded = False

    @staticmethod
    def _normalize_student_id(student_id):
        return (student_id or "").strip()

    @staticmethod
    def _normalize_email(email):
        return (email or "").strip().lower()

    def refresh_duplicate_sets(self):
        """Rebuild duplicate-detection sets from all student records."""
        rows = self._student_repository.find_duplicate_check_rows()

        self.existing_student_ids.clear()
        self.existing_emails.clear()
        self._student_registry.clear()

        for row in rows:
            student_db_id = row["id"]
            student_id = self._normalize_student_id(row["student_id"])
            email = self._normalize_email(row["email"])

            if student_id:
                self.existing_student_ids.add(student_id)
            if email:
                self.existing_emails.add(email)

            self._student_registry[student_db_id] = (student_id, email)

        self._sets_loaded = True

    def _ensure_sets_loaded(self):
        if not self._sets_loaded:
            self.refresh_duplicate_sets()

    def _belongs_to_student_db_id(self, field, value, student_db_id):
        registry_entry = self._student_registry.get(student_db_id)
        if registry_entry is None:
            return False

        stored_student_id, stored_email = registry_entry
        if field == "student_id":
            return stored_student_id == value
        return stored_email == value

    def is_duplicate_student_id(self, student_id, exclude_student_db_id=None):
        self._ensure_sets_loaded()

        normalized_id = self._normalize_student_id(student_id)
        if not normalized_id:
            return False

        if normalized_id not in self.existing_student_ids:
            return False

        if exclude_student_db_id is None:
            return True

        return not self._belongs_to_student_db_id(
            "student_id", normalized_id, exclude_student_db_id
        )

    def is_duplicate_email(self, email, exclude_student_db_id=None):
        self._ensure_sets_loaded()

        normalized_email = self._normalize_email(email)
        if not normalized_email:
            return False

        if normalized_email not in self.existing_emails:
            return False

        if exclude_student_db_id is None:
            return True

        return not self._belongs_to_student_db_id(
            "email", normalized_email, exclude_student_db_id
        )

    def validate_no_duplicates(self, student_id, email, exclude_student_db_id=None):
        if self.is_duplicate_student_id(student_id, exclude_student_db_id):
            raise DuplicateStudentError(
                "student_id",
                self._normalize_student_id(student_id),
            )

        if self.is_duplicate_email(email, exclude_student_db_id):
            raise DuplicateStudentError(
                "email",
                (email or "").strip(),
            )

    def register_student_in_sets(self, student):
        self._ensure_sets_loaded()

        student_id = self._normalize_student_id(student.student_id)
        email = self._normalize_email(student.email)

        if student_id:
            self.existing_student_ids.add(student_id)
        if email:
            self.existing_emails.add(email)

        if student.id is not None:
            self._student_registry[student.id] = (student_id, email)

    def unregister_student_from_sets(self, student):
        self._ensure_sets_loaded()

        student_id = self._normalize_student_id(student.student_id)
        email = self._normalize_email(student.email)

        if student_id:
            self.existing_student_ids.discard(student_id)
        if email:
            self.existing_emails.discard(email)

        if student.id is not None:
            self._student_registry.pop(student.id, None)

    def update_registered_student(self, old_student, new_student):
        self.unregister_student_from_sets(old_student)
        self.register_student_in_sets(new_student)


def refresh_duplicate_sets():
    from services.container import get_container

    return get_container().duplicate_detection_service.refresh_duplicate_sets()


def validate_no_duplicates(student_id, email, exclude_student_db_id=None):
    from services.container import get_container

    return get_container().duplicate_detection_service.validate_no_duplicates(
        student_id, email, exclude_student_db_id
    )


def register_student_in_sets(student):
    from services.container import get_container

    return get_container().duplicate_detection_service.register_student_in_sets(student)


def unregister_student_from_sets(student):
    from services.container import get_container

    return get_container().duplicate_detection_service.unregister_student_from_sets(
        student
    )


def update_registered_student(old_student, new_student):
    from services.container import get_container

    return get_container().duplicate_detection_service.update_registered_student(
        old_student, new_student
    )
