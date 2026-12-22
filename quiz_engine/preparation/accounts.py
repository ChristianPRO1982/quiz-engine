"""Transactional account credential verification."""

import secrets
import string
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from sqlalchemy import func, or_, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from quiz_engine.preparation.account_state import (
    expire_temporary_password,
    record_failure,
    reset_failures,
)
from quiz_engine.preparation.models import (
    Account,
    AccountCredentials,
    AccountIdentity,
    AccountModerationEvent,
    AccountProfile,
    AccountRecoveryRequest,
    AccountRole,
)


class AuthenticationResult(StrEnum):
    ACCEPTED = "accepted"
    INCORRECT = "incorrect"
    PAUSED = "paused"
    BLOCKED = "blocked"
    PASSWORD_CHANGE_REQUIRED = "password_change_required"
    DISABLED = "disabled"


hasher = PasswordHasher()


def hash_credential(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("A credential is required")
    return hasher.hash(value)


def matches_credential(stored: str, supplied: str) -> bool:
    try:
        return hasher.verify(stored, supplied)
    except (VerifyMismatchError, InvalidHashError, VerificationError):
        return False


def find_local_account(session: Session, identifier: str) -> AccountProfile | None:
    """Resolve a pseudo or email without ever using it as a stable account ID."""
    identifier = identifier.strip()
    if not identifier:
        return None
    statement = select(AccountProfile).where(
        or_(
            func.lower(AccountProfile.username) == func.lower(identifier),
            func.lower(AccountProfile.email) == func.lower(identifier),
        )
    )
    matches = list(session.scalars(statement.limit(2)))
    if len(matches) > 1:
        raise ValueError("Ambiguous account identifier")
    return matches[0] if matches else None


def resolve_external_account(
    session: Session, provider: str, subject: str
) -> UUID | None:
    """Resolve only explicit provider/subject mappings to a stable account ID."""
    if not provider or not subject:
        return None
    identity = session.get(AccountIdentity, (provider, subject))
    return identity.account_id if identity else None


def resolve_authenticated_account(
    session: Session,
    *,
    provider: str,
    subject: str,
    now: datetime,
) -> UUID | None:
    """Resolve an authenticated identity and reject inactive local accounts.

    The caller must commit the transaction to persist temporary-password expiry.
    External subjects must already have an explicit account mapping.
    """
    if provider == "local":
        try:
            account_id = UUID(subject)
        except (ValueError, TypeError, AttributeError):
            return None
        credentials = session.scalar(
            select(AccountCredentials)
            .where(AccountCredentials.account_id == account_id)
            .with_for_update()
        )
        profile = session.get(AccountProfile, account_id)
        if credentials is None or profile is None or not profile.enabled:
            return None
        expire_temporary_password(credentials, now)
        if credentials.blocked_at is not None:
            return None
        return account_id
    return resolve_external_account(session, provider, subject)


def display_name(profile: AccountProfile) -> str:
    """Apply the account's chosen display format."""
    if profile.display_format == "username":
        return profile.username or ""
    if profile.display_format == "first_name":
        return profile.first_name or ""
    if profile.display_format == "first_last":
        return " ".join(filter(None, (profile.first_name, profile.last_name)))
    if profile.display_format == "last_first":
        return " ".join(filter(None, (profile.last_name, profile.first_name)))
    raise ValueError("Unknown display format")


def create_local_account(
    session: Session,
    *,
    username: str,
    first_name: str,
    last_name: str,
    email: str | None,
    password: str,
    question_id: int,
    answer: str,
    display_format: str = "username",
) -> Account:
    username, first_name, last_name = (
        value.strip() for value in (username, first_name, last_name)
    )
    email = (email.strip() or None) if email else None
    if not username or not first_name or not last_name:
        raise ValueError("Username, first name and last name are required")
    if question_id not in range(1, 6):
        raise ValueError("Unknown secret question")
    if display_format not in {"username", "first_name", "first_last", "last_first"}:
        raise ValueError("Unknown display format")
    if email and username.casefold() == email.casefold():
        raise ValueError("Username and email must differ")
    password_hash = hash_credential(password)
    answer_hash = hash_credential(answer)
    session.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:key))"),
        {"key": "quiz_engine.local_account_identifiers"},
    )
    identifiers = [username.lower()]
    if email:
        identifiers.append(email.lower())
    existing = session.scalar(
        select(AccountProfile.account_id).where(
            or_(
                func.lower(AccountProfile.username).in_(identifiers),
                func.lower(AccountProfile.email).in_(identifiers),
            )
        )
    )
    if existing is not None:
        raise ValueError("Username or email is already in use")
    account = Account()
    session.add(account)
    session.flush()
    session.add_all(
        [
            AccountProfile(
                account_id=account.id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                display_format=display_format,
            ),
            AccountCredentials(
                account_id=account.id,
                password_hash=password_hash,
                question_id=question_id,
                answer_hash=answer_hash,
            ),
        ]
    )
    session.flush()
    return account


def recover_password(
    session: Session,
    account_id: UUID,
    answer: str,
    new_password: str,
    *,
    now: datetime,
) -> AuthenticationResult:
    """Verify a secret answer and replace the password atomically on success."""
    credentials = session.scalar(
        select(AccountCredentials)
        .where(AccountCredentials.account_id == account_id)
        .with_for_update()
    )
    profile = session.get(AccountProfile, account_id)
    if credentials is None or profile is None or not profile.enabled:
        return AuthenticationResult.DISABLED
    expire_temporary_password(credentials, now)
    if credentials.blocked_at is not None:
        return AuthenticationResult.BLOCKED
    if credentials.answer_pause_until and credentials.answer_pause_until > now:
        return AuthenticationResult.PAUSED
    if not matches_credential(credentials.answer_hash, answer):
        record_failure(credentials, "answer", now)
        return AuthenticationResult.INCORRECT
    credentials.auth_version = (credentials.auth_version or 0) + 1
    credentials.password_hash = hash_credential(new_password)
    credentials.temporary_password_hash = None
    credentials.temporary_password_expires_at = None
    credentials.temporary_was_blocked = False
    credentials.temporary_blocked_reason = None
    reset_failures(credentials)
    return AuthenticationResult.ACCEPTED


def request_recovery(session: Session, account_id: UUID) -> None:
    """Record one open request per account without resetting its creation time."""
    if session.get(AccountProfile, account_id) is None:
        raise LookupError("Account not found")
    session.execute(
        insert(AccountRecoveryRequest)
        .values(account_id=account_id)
        .on_conflict_do_nothing(index_elements=[AccountRecoveryRequest.account_id])
    )


def moderate_recovery(
    session: Session,
    account_id: UUID,
    moderator_id: UUID,
    *,
    temporary: bool,
    now: datetime,
) -> str | None:
    """Unblock an account and optionally return a one-time display password."""
    if session.get(AccountRole, (moderator_id, "moderator")) is None:
        raise PermissionError("Moderator role required")
    credentials = session.scalar(
        select(AccountCredentials)
        .where(AccountCredentials.account_id == account_id)
        .with_for_update()
    )
    profile = session.get(AccountProfile, account_id)
    if credentials is None or profile is None or not profile.enabled:
        raise LookupError("Account not found")
    expire_temporary_password(credentials, now)
    request = session.get(AccountRecoveryRequest, account_id, with_for_update=True)
    if credentials.blocked_at is None and request is None:
        raise ValueError("Account has no pending recovery or block")
    was_blocked = credentials.blocked_at is not None
    reason = credentials.blocked_reason
    password = None
    if temporary:
        password = "".join(secrets.choice(string.ascii_uppercase) for _ in range(12))
        credentials.temporary_password_hash = hash_credential(password)
        credentials.temporary_password_expires_at = now + timedelta(hours=24)
        credentials.temporary_was_blocked = was_blocked
        credentials.temporary_blocked_reason = reason
    else:
        credentials.temporary_password_hash = None
        credentials.temporary_password_expires_at = None
        credentials.temporary_was_blocked = False
        credentials.temporary_blocked_reason = None
    credentials.auth_version = (credentials.auth_version or 0) + 1
    credentials.blocked_at = None
    credentials.blocked_reason = None
    reset_failures(credentials)
    if request is not None:
        session.delete(request)
    session.add(
        AccountModerationEvent(
            account_id=account_id,
            moderator_id=moderator_id,
            created_at=now,
            temporary_password=temporary,
        )
    )
    session.flush()
    return password


def verify_password(
    session: Session,
    account_id: UUID,
    password: str,
    *,
    temporary: bool,
    now: datetime,
) -> AuthenticationResult:
    """Verify one attempt. Callers must commit failures as well as successes."""
    credentials = session.scalar(
        select(AccountCredentials)
        .where(AccountCredentials.account_id == account_id)
        .with_for_update()
    )
    profile = session.get(AccountProfile, account_id)
    if credentials is None or profile is None or not profile.enabled:
        return AuthenticationResult.DISABLED
    expire_temporary_password(credentials, now)
    if credentials.blocked_at is not None:
        return AuthenticationResult.BLOCKED
    if credentials.password_pause_until and credentials.password_pause_until > now:
        return AuthenticationResult.PAUSED
    target = (
        credentials.temporary_password_hash if temporary else credentials.password_hash
    )
    if target is None or not matches_credential(target, password):
        record_failure(credentials, "password", now)
        return AuthenticationResult.INCORRECT
    reset_failures(credentials)
    if temporary:
        return AuthenticationResult.PASSWORD_CHANGE_REQUIRED
    credentials.temporary_password_hash = None
    credentials.temporary_password_expires_at = None
    credentials.temporary_was_blocked = False
    credentials.temporary_blocked_reason = None
    return AuthenticationResult.ACCEPTED


def change_temporary_password(
    session: Session,
    account_id: UUID,
    temporary_password: str,
    new_password: str,
    *,
    now: datetime,
) -> AuthenticationResult:
    """Replace the credential only after verifying the temporary password."""
    if not new_password:
        raise ValueError("A credential is required")
    result = verify_password(
        session, account_id, temporary_password, temporary=True, now=now
    )
    if result != AuthenticationResult.PASSWORD_CHANGE_REQUIRED:
        return result
    credentials = session.get(AccountCredentials, account_id)
    credentials.auth_version = (credentials.auth_version or 0) + 1
    credentials.password_hash = hash_credential(new_password)
    credentials.temporary_password_hash = None
    credentials.temporary_password_expires_at = None
    credentials.temporary_was_blocked = False
    credentials.temporary_blocked_reason = None
    return AuthenticationResult.ACCEPTED
