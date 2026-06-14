"""
Course service layer.

Phase 18: Course CRUD, student assignment, and course-to-student mapping cache.
Phase 37: Persistence delegated to repositories.
Phase 38: Dependencies injected via constructor.
UI screens must call these functions — never SQL directly.
"""

from models.student import Student
from exceptions import DatabaseError, StudentNotFoundError, ValidationError


class CourseService:
    """Course business logic with injected repositories and collaborators."""

    def __init__(
        self,
        course_repository,
        student_repository,
        student_service=None,
        attendance_service=None,
    ):
        self._course_repository = course_repository
        self._student_repository = student_repository
        self._student_service = student_service
        self._attendance_service = attendance_service
        self.course_students = {}

    def refresh_course_students(self):
        self.course_students.clear()
        students = self._student_service.get_all_students()
        for student in students:
            course_code = (student.course or "").strip()
            if not course_code:
                continue
            self.course_students.setdefault(course_code, []).append(student)
        return self.course_students

    def get_students_for_course(self, course_code):
        if not self.course_students:
            self.refresh_course_students()
        return list(self.course_students.get(course_code.strip(), []))

    def add_course(self, course):
        return self._course_repository.insert(course)

    def update_course(self, course):
        updated, old_code = self._course_repository.update(course)
        if not updated:
            return False

        if old_code and old_code != course.course_code.strip():
            self._student_repository.update_course_references(
                old_code, course.course_code.strip()
            )

        self.refresh_course_students()
        self._attendance_service.refresh_student_cache()
        return True

    def delete_course(self, course_id):
        course = self._course_repository.find_by_id(course_id)
        if course is None:
            return False

        self.refresh_course_students()
        assigned = self.course_students.get(course.course_code, [])
        if assigned:
            raise ValidationError(
                f"Cannot delete course '{course.course_code}' while {len(assigned)} "
                "student(s) are assigned to it."
            )

        deleted_code = self._course_repository.delete(course_id)
        if deleted_code is None:
            return False

        self.refresh_course_students()
        return True

    def get_all_courses(self):
        return self._course_repository.find_all()

    def get_course_by_id(self, course_id):
        return self._course_repository.find_by_id(course_id)

    def get_course_by_code(self, course_code):
        return self._course_repository.find_by_code(course_code)

    def assign_course_to_student(self, student_id, course_code):
        student_id = student_id.strip()
        course_code = course_code.strip()

        if not student_id:
            raise ValidationError("Student ID is required.")
        if not course_code:
            raise ValidationError("Course selection is required.")

        self._attendance_service.refresh_student_cache()
        student = self._attendance_service.lookup_student(student_id)
        if student is None:
            raise StudentNotFoundError(student_id=student_id)

        course = self.get_course_by_code(course_code)
        if course is None:
            raise ValidationError(f"Course '{course_code}' was not found.")

        updated = self._student_repository.assign_course(student.id, course.course_code)
        if not updated:
            raise DatabaseError("Unable to assign the course to the student.")

        updated_student = Student(
            id=student.id,
            student_id=student.student_id,
            name=student.name,
            email=student.email,
            phone=student.phone,
            course=course.course_code,
        )
        self.refresh_course_students()
        self._attendance_service.refresh_student_cache()
        return updated_student


def refresh_course_students():
    from services.container import get_container

    return get_container().course_service.refresh_course_students()


def get_students_for_course(course_code):
    from services.container import get_container

    return get_container().course_service.get_students_for_course(course_code)


def add_course(course):
    from services.container import get_container

    return get_container().course_service.add_course(course)


def update_course(course):
    from services.container import get_container

    return get_container().course_service.update_course(course)


def delete_course(course_id):
    from services.container import get_container

    return get_container().course_service.delete_course(course_id)


def get_all_courses():
    from services.container import get_container

    return get_container().course_service.get_all_courses()


def get_course_by_id(course_id):
    from services.container import get_container

    return get_container().course_service.get_course_by_id(course_id)


def get_course_by_code(course_code):
    from services.container import get_container

    return get_container().course_service.get_course_by_code(course_code)


def assign_course_to_student(student_id, course_code):
    from services.container import get_container

    return get_container().course_service.assign_course_to_student(
        student_id, course_code
    )


def __getattr__(name):
    if name == "course_students":
        from services.container import get_container

        return get_container().course_service.course_students
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
