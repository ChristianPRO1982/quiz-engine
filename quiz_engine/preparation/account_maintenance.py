"""Maintenance for local accounts and their moderation history."""

from datetime import timedelta

from sqlalchemy import delete, func, literal, select, text
from sqlalchemy.orm import Session

from quiz_engine.preparation.account_state import expire_temporary_password
from quiz_engine.preparation.models import (
    Account,
    AccountCredentials,
    AccountModerationEvent,
    LocalAccess,
)


def maintain_local_accounts(session: Session) -> None:
    """Apply expired temporary credentials and retention rules atomically."""
    now = session.scalar(select(func.clock_timestamp()))
    session.execute(delete(LocalAccess).where(LocalAccess.expires_at <= now))
    expired = session.scalars(
        select(AccountCredentials)
        .where(
            AccountCredentials.temporary_password_expires_at.is_not(None),
            AccountCredentials.temporary_password_expires_at <= now,
        )
        .with_for_update(skip_locked=True)
    )
    for credentials in expired:
        expire_temporary_password(credentials, now)
    session.flush()

    blocked = session.scalars(
        select(AccountCredentials)
        .where(
            AccountCredentials.blocked_at.is_not(None),
            AccountCredentials.blocked_at <= now - timedelta(days=62),
        )
        .with_for_update(skip_locked=True)
    )
    for credentials in blocked:
        account = session.get(Account, credentials.account_id)
        if account is not None:
            session.delete(account)
    session.execute(
        delete(AccountModerationEvent).where(
            AccountModerationEvent.created_at
            <= literal(now) - text("interval '3 months'")
        )
    )
