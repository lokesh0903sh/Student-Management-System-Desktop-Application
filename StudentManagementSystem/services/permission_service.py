"""
Permission service.

Phase 36: Role-based authorization — maps roles to permissions and guards screens.
Phase 38: UserRoleRepository injected via constructor.
Authorization answers *what* an authenticated user may do (principle of least privilege).
"""

from exceptions import PermissionDeniedError

PERMISSION_FULL_ACCESS = "full_access"
PERMISSION_ATTENDANCE = "attendance"
PERMISSION_MARKS = "marks"
PERMISSION_REPORTS = "reports"
PERMISSION_STUDENT_CRUD = "student_crud"
PERMISSION_SEARCH = "search"

ROLE_PERMISSION_MAP = {
    "Admin": {PERMISSION_FULL_ACCESS},
    "Teacher": {PERMISSION_ATTENDANCE, PERMISSION_MARKS, PERMISSION_REPORTS},
    "Staff": {PERMISSION_STUDENT_CRUD, PERMISSION_SEARCH},
}

SCREEN_ADD_STUDENT = "add_student"
SCREEN_STUDENT_LIST = "student_list"
SCREEN_ATTENDANCE = "attendance"
SCREEN_MARKS = "marks"
SCREEN_COURSES = "courses"
SCREEN_ACTIVITY_LOGS = "activity_logs"
SCREEN_AUDIT_TRAIL = "audit_trail"
SCREEN_NOTIFICATIONS = "notifications"
SCREEN_TOP_PERFORMERS = "top_performers"
SCREEN_STUDENT_PHOTOS = "student_photos"
SCREEN_EXPORT_REPORTS = "export_reports"
SCREEN_PDF_REPORTS = "pdf_reports"
SCREEN_CHARTS = "charts_analytics"
SCREEN_SETTINGS = "settings"
SCREEN_PERFORMANCE = "performance_review"
SCREEN_BACKUP_RESTORE = "backup_restore"
SCREEN_GLOBAL_SEARCH = "global_search"

SCREEN_PERMISSION_MAP = {
    SCREEN_ADD_STUDENT: PERMISSION_STUDENT_CRUD,
    SCREEN_STUDENT_LIST: (PERMISSION_STUDENT_CRUD, PERMISSION_SEARCH),
    SCREEN_ATTENDANCE: PERMISSION_ATTENDANCE,
    SCREEN_MARKS: PERMISSION_MARKS,
    SCREEN_COURSES: PERMISSION_FULL_ACCESS,
    SCREEN_ACTIVITY_LOGS: PERMISSION_FULL_ACCESS,
    SCREEN_AUDIT_TRAIL: PERMISSION_FULL_ACCESS,
    SCREEN_NOTIFICATIONS: PERMISSION_FULL_ACCESS,
    SCREEN_TOP_PERFORMERS: PERMISSION_REPORTS,
    SCREEN_STUDENT_PHOTOS: PERMISSION_STUDENT_CRUD,
    SCREEN_EXPORT_REPORTS: PERMISSION_REPORTS,
    SCREEN_PDF_REPORTS: PERMISSION_REPORTS,
    SCREEN_CHARTS: PERMISSION_REPORTS,
    SCREEN_SETTINGS: PERMISSION_FULL_ACCESS,
    SCREEN_PERFORMANCE: PERMISSION_FULL_ACCESS,
    SCREEN_BACKUP_RESTORE: PERMISSION_FULL_ACCESS,
    SCREEN_GLOBAL_SEARCH: (
        PERMISSION_SEARCH,
        PERMISSION_FULL_ACCESS,
        PERMISSION_STUDENT_CRUD,
        PERMISSION_ATTENDANCE,
        PERMISSION_MARKS,
    ),
}


class PermissionService:
    """Authorization checks using injected user role repository."""

    def __init__(self, user_role_repository):
        self._user_role_repository = user_role_repository

    @staticmethod
    def _permission_codes_for_roles(role_names):
        codes = set()
        for role_name in role_names:
            codes.update(ROLE_PERMISSION_MAP.get(role_name, set()))
        return codes

    def get_role_names_for_user(self, user_id):
        roles = self._user_role_repository.get_roles_for_user(user_id)
        return [role.name for role in roles]

    def get_permission_codes_for_user(self, user_id):
        role_names = self.get_role_names_for_user(user_id)
        return self._permission_codes_for_roles(role_names)

    def has_permission(self, user_id, permission_code):
        codes = self.get_permission_codes_for_user(user_id)
        if PERMISSION_FULL_ACCESS in codes:
            return True
        return permission_code in codes

    def can_access_screen(self, user_id, screen_key):
        required = SCREEN_PERMISSION_MAP.get(screen_key)
        if required is None:
            return False
        if isinstance(required, tuple):
            return any(self.has_permission(user_id, code) for code in required)
        return self.has_permission(user_id, required)

    def require_screen_access(self, user_id, screen_key):
        if not self.can_access_screen(user_id, screen_key):
            role_names = self.get_role_names_for_user(user_id)
            role_label = ", ".join(role_names) if role_names else "your role"
            raise PermissionDeniedError(
                f"Access denied. {role_label} does not have permission for this action."
            )

    def get_accessible_screen_keys(self, user_id):
        return [
            screen_key
            for screen_key in SCREEN_PERMISSION_MAP
            if self.can_access_screen(user_id, screen_key)
        ]


def get_role_names_for_user(user_id):
    from services.container import get_container

    return get_container().permission_service.get_role_names_for_user(user_id)


def get_permission_codes_for_user(user_id):
    from services.container import get_container

    return get_container().permission_service.get_permission_codes_for_user(user_id)


def has_permission(user_id, permission_code):
    from services.container import get_container

    return get_container().permission_service.has_permission(user_id, permission_code)


def can_access_screen(user_id, screen_key):
    from services.container import get_container

    return get_container().permission_service.can_access_screen(user_id, screen_key)


def require_screen_access(user_id, screen_key):
    from services.container import get_container

    return get_container().permission_service.require_screen_access(user_id, screen_key)


def get_accessible_screen_keys(user_id):
    from services.container import get_container

    return get_container().permission_service.get_accessible_screen_keys(user_id)
