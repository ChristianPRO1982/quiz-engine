"""Account lock and recovery state transitions."""

from datetime import datetime, timedelta

from quiz_engine.preparation.models import AccountCredentials


def record_failure(credentials: AccountCredentials, kind: str, now: datetime) -> None:
    if kind not in {"password", "answer"}:
        raise ValueError("Unknown attempt kind")
    if credentials.blocked_at is not None:
        raise ValueError("Account is blocked")
    count_name = f"{kind}_failures"
    pause_name = f"{kind}_pause_until"
    pause = getattr(credentials, pause_name)
    if pause is not None and pause > now:
        raise ValueError("Attempt is paused")
    count = getattr(credentials, count_name) + 1
    setattr(credentials, count_name, count)
    thresholds = (5, 10, 15) if kind == "password" else (2, 3, 4)
    if count >= thresholds[2]:
        credentials.auth_version = (credentials.auth_version or 0) + 1
        credentials.blocked_at = now
        credentials.blocked_reason = kind
        setattr(credentials, pause_name, None)
    elif count == thresholds[1]:
        setattr(credentials, pause_name, now + timedelta(minutes=15))
    elif count == thresholds[0]:
        setattr(credentials, pause_name, now + timedelta(minutes=5))
    else:
        setattr(credentials, pause_name, None)


def reset_failures(credentials: AccountCredentials) -> None:
    credentials.password_failures = 0
    credentials.answer_failures = 0
    credentials.password_pause_until = None
    credentials.answer_pause_until = None


def expire_temporary_password(credentials: AccountCredentials, now: datetime) -> None:
    expiry = credentials.temporary_password_expires_at
    if expiry is None or expiry > now:
        return
    credentials.temporary_password_hash = None
    credentials.temporary_password_expires_at = None
    if credentials.temporary_was_blocked:
        credentials.auth_version = (credentials.auth_version or 0) + 1
        credentials.blocked_at = expiry
        credentials.blocked_reason = credentials.temporary_blocked_reason
        if credentials.blocked_reason not in {"password", "answer"}:
            raise ValueError("Missing original block reason")
    credentials.temporary_was_blocked = False
    credentials.temporary_blocked_reason = None
