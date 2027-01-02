"""Account lock thresholds and expiry behavior."""

from datetime import UTC, datetime, timedelta

import pytest

from quiz_engine.preparation.account_state import (
    expire_temporary_password,
    record_failure,
    reset_failures,
)
from quiz_engine.preparation.models import AccountCredentials


def credentials():
    return AccountCredentials(
        password_failures=0,
        answer_failures=0,
        temporary_was_blocked=False,
    )


@pytest.mark.parametrize(
    ("kind", "first", "second", "last"),
    [("password", 5, 10, 15), ("answer", 2, 3, 4)],
)
def test_failure_thresholds(kind, first, second, last):
    account = credentials()
    now = datetime(2026, 1, 1, tzinfo=UTC)
    for _ in range(first):
        record_failure(account, kind, now)
    assert getattr(account, f"{kind}_pause_until") == now + timedelta(minutes=5)
    with pytest.raises(ValueError, match="paused"):
        record_failure(account, kind, now)
    now += timedelta(minutes=5)
    for _ in range(second - first):
        record_failure(account, kind, now)
    assert getattr(account, f"{kind}_pause_until") == now + timedelta(minutes=15)
    now += timedelta(minutes=15)
    for _ in range(last - second):
        record_failure(account, kind, now)
    assert account.blocked_at == now
    assert account.blocked_reason == kind
    with pytest.raises(ValueError, match="blocked"):
        record_failure(account, kind, now)
    reset_failures(account)
    assert account.password_failures == account.answer_failures == 0


def test_temporary_expiry_reblocks_from_expiry_time():
    account = credentials()
    expiry = datetime(2026, 1, 1, tzinfo=UTC)
    account.temporary_password_hash = "hash"
    account.temporary_password_expires_at = expiry
    account.temporary_was_blocked = True
    account.temporary_blocked_reason = "answer"
    expire_temporary_password(account, expiry + timedelta(days=2))
    assert account.blocked_at == expiry
    assert account.blocked_reason == "answer"
    assert account.temporary_password_hash is None
