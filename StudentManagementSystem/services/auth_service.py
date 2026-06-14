"""
Authentication service.

Phase 36: Validates credentials and establishes an authenticated session.
Phase 38: Repositories injected via constructor — AuthService(user_repository).
Phase 54: bcrypt passwords, failed-login lockout, session timeout, role verification.
Authentication answers *who* the user is; authorization is handled separately.
"""

from exceptions import (
    AccountLockedError,
    AuthenticationError,
    SessionExpiredError,
)
from services.auth_session import (
    clear_session,
    get_current_user,
    get_inactivity_seconds,
    is_session_expired,
    start_session,
    touch_session,
)
from services.password_service import verify_password
from utils.app_logger import log_login, log_logout


class AuthService:
    """Authentication logic with injected user repositories and security services."""

    def __init__(
        self,
        user_repository,
        user_role_repository,
        config_service=None,
        login_protection_service=None,
        permission_service=None,
    ):
        self._user_repository = user_repository
        self._user_role_repository = user_role_repository
        self._config_service = config_service
        self._login_protection = login_protection_service
        self._permission_service = permission_service

    def _get_session_timeout_seconds(self):
        if self._config_service is None:
            return 30 * 60
        return self._config_service.get_session_timeout_minutes() * 60

    def verify_user_roles(self, user):
        """
        Role verification — authenticated users must have at least one assigned role.

        Returns:
            True when the user has one or more roles.
        """
        if user is None:
            return False

        roles = user.roles or self._user_role_repository.get_roles_for_user(user.id)
        user.roles = roles
        return bool(roles)

    def authenticate(self, username, password):
        """
        Validate credentials, verify roles, and start a timed session.

        Raises:
            AccountLockedError: When the account is temporarily locked.
            AuthenticationError: When credentials or role assignment is invalid.
        """
        cleaned_username = username.strip()

        if self._login_protection is not None:
            self._login_protection.ensure_not_locked(cleaned_username)

        user = self._user_repository.find_by_username(cleaned_username)
        if user is None or not verify_password(password, user.password):
            if self._login_protection is not None:
                self._login_protection.record_failed_attempt(cleaned_username)
            log_login(cleaned_username, success=False)
            raise AuthenticationError("Invalid username or password.")

        user.roles = self._user_role_repository.get_roles_for_user(user.id)
        if not self.verify_user_roles(user):
            if self._login_protection is not None:
                self._login_protection.record_failed_attempt(cleaned_username)
            log_login(cleaned_username, success=False)
            raise AuthenticationError(
                "This account has no assigned role and cannot access the system."
            )

        if self._login_protection is not None:
            self._login_protection.reset_attempts(cleaned_username)

        start_session(user)
        log_login(user.username, success=True)
        return user

    def ensure_active_session(self):
        """
        Validate that the current session is active, authorized, and not expired.

        Raises:
            SessionExpiredError: When no session exists or inactivity timeout elapsed.
            AuthenticationError: When the user's roles are no longer valid.
        """
        user = get_current_user()
        if user is None:
            raise SessionExpiredError()

        timeout_seconds = self._get_session_timeout_seconds()
        if is_session_expired(timeout_seconds):
            self.logout()
            raise SessionExpiredError()

        fresh_roles = self._user_role_repository.get_roles_for_user(user.id)
        user.roles = fresh_roles
        if not self.verify_user_roles(user):
            self.logout()
            raise AuthenticationError(
                "Your account no longer has an assigned role. Please contact an administrator."
            )

        touch_session()
        return user

    def get_session_status(self):
        """Return session metadata for UI display and timeout checks."""
        user = get_current_user()
        timeout_seconds = self._get_session_timeout_seconds()
        inactivity = get_inactivity_seconds()

        remaining_seconds = None
        if inactivity is not None:
            remaining_seconds = max(0, int(timeout_seconds - inactivity))

        return {
            "user": user,
            "is_active": user is not None and not is_session_expired(timeout_seconds),
            "timeout_seconds": timeout_seconds,
            "inactivity_seconds": inactivity,
            "remaining_seconds": remaining_seconds,
        }

    def logout(self):
        user = get_current_user()
        username = user.username if user is not None else None
        clear_session()
        log_logout(username)

    def get_authenticated_user(self):
        return get_current_user()


def authenticate(username, password):
    from services.container import get_container

    return get_container().auth_service.authenticate(username, password)


def ensure_active_session():
    from services.container import get_container

    return get_container().auth_service.ensure_active_session()


def get_session_status():
    from services.container import get_container

    return get_container().auth_service.get_session_status()


def logout():
    from services.container import get_container

    return get_container().auth_service.logout()


def get_authenticated_user():
    from services.container import get_container

    return get_container().auth_service.get_authenticated_user()


def verify_user_roles(user):
    from services.container import get_container

    return get_container().auth_service.verify_user_roles(user)
