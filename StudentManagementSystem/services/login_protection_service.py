"""
Failed login protection service.

Phase 54: Temporary account lockout after repeated failed authentication attempts.
"""

from datetime import datetime, timedelta

from exceptions import AccountLockedError


class LoginProtectionService:
    """Tracks failed login attempts and enforces temporary lockouts."""

    def __init__(self, config_service):
        self._config_service = config_service
        self._attempts = {}

    def _now(self):
        return datetime.now()

    def _get_state(self, username):
        normalized = (username or "").strip().lower()
        if normalized not in self._attempts:
            self._attempts[normalized] = {
                "count": 0,
                "locked_until": None,
            }
        return normalized, self._attempts[normalized]

    def is_locked(self, username):
        """Return True if the username is currently locked."""
        _, state = self._get_state(username)
        locked_until = state.get("locked_until")
        if locked_until is None:
            return False

        if self._now() >= locked_until:
            state["count"] = 0
            state["locked_until"] = None
            return False

        return True

    def get_locked_until_label(self, username):
        """Return a human-readable lock expiry time for UI messages."""
        _, state = self._get_state(username)
        locked_until = state.get("locked_until")
        if locked_until is None:
            return None
        return locked_until.strftime("%Y-%m-%d %H:%M:%S")

    def ensure_not_locked(self, username):
        """Raise AccountLockedError when the account is locked."""
        if not self.is_locked(username):
            return

        raise AccountLockedError(
            username=(username or "").strip(),
            locked_until=self.get_locked_until_label(username),
        )

    def record_failed_attempt(self, username):
        """Increment failed attempts and lock the account when the limit is reached."""
        normalized, state = self._get_state(username)
        if self.is_locked(normalized):
            return state

        state["count"] = int(state.get("count", 0)) + 1
        max_attempts = self._config_service.get_max_failed_login_attempts()

        if state["count"] >= max_attempts:
            lockout_minutes = self._config_service.get_login_lockout_minutes()
            state["locked_until"] = self._now() + timedelta(minutes=lockout_minutes)

        return state

    def reset_attempts(self, username):
        """Clear failed attempts after a successful login."""
        normalized, state = self._get_state(username)
        state["count"] = 0
        state["locked_until"] = None
        return state

    def get_failed_attempt_count(self, username):
        """Return the current failed attempt count for a username."""
        _, state = self._get_state(username)
        return int(state.get("count", 0))
