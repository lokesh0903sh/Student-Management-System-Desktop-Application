"""Repository layer — data access for domain and RBAC entities (Phase 37)."""

from repositories.attendance_repository import AttendanceRepository
from repositories.course_repository import CourseRepository
from repositories.marks_repository import MarksRepository
from repositories.student_repository import StudentRepository
from repositories.user_repository import UserRepository

__all__ = [
    "AttendanceRepository",
    "CourseRepository",
    "MarksRepository",
    "StudentRepository",
    "UserRepository",
]
