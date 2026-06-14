"""
Authenticated session state.

Phase 36: Holds the currently logged-in user for authorization checks.
Phase 54: Session timestamps and inactivity timeout support.
"""

from datetime import datetime

_session = {
    "user": None,
    "started_at": None,
    "last_activity_at": None,
}


def start_session(user):
    """Store the authenticated user and initialize session timestamps."""
    now = datetime.now()
    _session["user"] = user
    _session["started_at"] = now
    _session["last_activity_at"] = now


def set_current_user(user):
    """Backward-compatible alias that also starts a timed session."""
    start_session(user)


def get_current_user():
    """Return the authenticated user or None if logged out."""
    return _session["user"]


def touch_session():
    """Refresh last activity time to extend the session."""
    if _session["user"] is not None:
        _session["last_activity_at"] = datetime.now()


def get_session_started_at():
    """Return when the current session started."""
    return _session["started_at"]


def get_last_activity_at():
    """Return when the user was last active in the current session."""
    return _session["last_activity_at"]


def get_inactivity_seconds():
    """Return seconds since the last recorded session activity."""
    last_activity = _session.get("last_activity_at")
    if last_activity is None:
        return None
    return (datetime.now() - last_activity).total_seconds()


def is_session_expired(timeout_seconds):
    """Return True when inactivity exceeds the configured timeout."""
    if _session["user"] is None:
        return True

    inactivity = get_inactivity_seconds()
    if inactivity is None:
        return True

    return inactivity > timeout_seconds


def clear_session():
    """Clear the active session on logout or timeout."""
    _session["user"] = None
    _session["started_at"] = None
    _session["last_activity_at"] = None
