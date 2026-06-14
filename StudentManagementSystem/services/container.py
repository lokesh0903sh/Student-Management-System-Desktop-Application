"""
Application composition root.

Phase 38: Wires repositories into services using constructor injection.
The container is the single place that decides which concrete implementations
are used at runtime (Inversion of Control).
"""

from repositories.attendance_repository import AttendanceRepository
from repositories.audit_log_repository import AuditLogRepository
from repositories.course_repository import CourseRepository
from repositories.marks_repository import MarksRepository
from repositories.permission_repository import PermissionRepository
from repositories.role_repository import RoleRepository
from repositories.student_repository import StudentRepository
from repositories.user_repository import UserRepository
from repositories.user_role_repository import UserRoleRepository
from services.advanced_search_service import AdvancedSearchService
from services.attendance_service import AttendanceService
from services.audit_service import AuditService
from services.auth_service import AuthService
from services.course_service import CourseService
from services.config_service import ConfigService
from services.duplicate_detection_service import DuplicateDetectionService
from services.global_search_service import GlobalSearchService
from services.login_protection_service import LoginProtectionService
from services.marks_service import MarksService
from services.pagination_service import PaginationService
from services.password_service import migrate_stored_passwords
from services.performance_service import PerformanceService
from services.permission_service import PermissionService
from services.student_service import StudentService
from validators.attendance_validator import AttendanceValidator
from validators.marks_validator import MarksValidator
from validators.student_validator import StudentValidator

_container = None


class AppContainer:
    """
    Builds the service graph for the application.

    Repositories and services can be overridden in tests:

        container = AppContainer(student_repository=FakeStudentRepository())
    """

    def __init__(
        self,
        student_repository=None,
        attendance_repository=None,
        marks_repository=None,
        course_repository=None,
        user_repository=None,
        user_role_repository=None,
        role_repository=None,
        permission_repository=None,
        audit_log_repository=None,
        config_service=None,
        student_validator=None,
        attendance_validator=None,
        marks_validator=None,
    ):
        self.student_repository = student_repository or StudentRepository()
        self.attendance_repository = attendance_repository or AttendanceRepository()
        self.marks_repository = marks_repository or MarksRepository()
        self.course_repository = course_repository or CourseRepository()
        self.user_repository = user_repository or UserRepository()
        self.user_role_repository = user_role_repository or UserRoleRepository()
        self.role_repository = role_repository or RoleRepository()
        self.permission_repository = permission_repository or PermissionRepository()

        self.audit_log_repository = audit_log_repository or AuditLogRepository()
        self.audit_service = AuditService(
            audit_log_repository=self.audit_log_repository,
        )

        self.config_service = config_service or ConfigService()
        self.login_protection_service = LoginProtectionService(
            config_service=self.config_service,
        )
        self.pagination_service = PaginationService(config_service=self.config_service)
        self.student_validator = student_validator or StudentValidator()
        self.attendance_validator = attendance_validator or AttendanceValidator()
        self.marks_validator = marks_validator or MarksValidator()

        self.performance_service = PerformanceService(
            student_repository=self.student_repository,
            attendance_repository=self.attendance_repository,
            marks_repository=self.marks_repository,
            course_repository=self.course_repository,
        )
        self.advanced_search_service = AdvancedSearchService(
            student_repository=self.student_repository,
            attendance_repository=self.attendance_repository,
            marks_repository=self.marks_repository,
            pagination_service=self.pagination_service,
        )
        self.global_search_service = GlobalSearchService(
            student_repository=self.student_repository,
            attendance_repository=self.attendance_repository,
            marks_repository=self.marks_repository,
            course_repository=self.course_repository,
        )
        self.duplicate_detection_service = DuplicateDetectionService(
            student_repository=self.student_repository,
        )
        self.student_service = StudentService(
            student_repository=self.student_repository,
            duplicate_detection_service=self.duplicate_detection_service,
            performance_service=self.performance_service,
            advanced_search_service=self.advanced_search_service,
            student_validator=self.student_validator,
            audit_service=self.audit_service,
        )
        self.attendance_service = AttendanceService(
            attendance_repository=self.attendance_repository,
            student_service=self.student_service,
            advanced_search_service=self.advanced_search_service,
            performance_service=self.performance_service,
            attendance_validator=self.attendance_validator,
        )
        self.marks_service = MarksService(
            marks_repository=self.marks_repository,
            attendance_service=self.attendance_service,
            advanced_search_service=self.advanced_search_service,
            performance_service=self.performance_service,
            marks_validator=self.marks_validator,
        )
        self.course_service = CourseService(
            course_repository=self.course_repository,
            student_repository=self.student_repository,
            student_service=self.student_service,
            attendance_service=self.attendance_service,
        )
        self.permission_service = PermissionService(
            user_role_repository=self.user_role_repository,
        )
        self.auth_service = AuthService(
            user_repository=self.user_repository,
            user_role_repository=self.user_role_repository,
            config_service=self.config_service,
            login_protection_service=self.login_protection_service,
            permission_service=self.permission_service,
        )


def init_container(container=None):
    """Initialize the global application container."""
    global _container
    _container = container or AppContainer()
    _container.config_service.load()
    migrate_stored_passwords(_container.user_repository)
    return _container


def get_container():
    """Return the active application container, creating a default if needed."""
    global _container
    if _container is None:
        _container = AppContainer()
        _container.config_service.load()
        migrate_stored_passwords(_container.user_repository)
    return _container
