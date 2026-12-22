"""Credential verification and durable account state transitions."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from test_preparation_database import postgres  # noqa: F401, F811

from quiz_engine.preparation.accounts import (
    AuthenticationResult,
    change_temporary_password,
    create_local_account,
    display_name,
    find_local_account,
    hash_credential,
    matches_credential,
    moderate_recovery,
    recover_password,
    request_recovery,
    resolve_authenticated_account,
    verify_password,
)
from quiz_engine.preparation.models import AccountCredentials, AccountProfile


class SessionStub:
    def __init__(self, credentials, profile):
        self.credentials = credentials
        self.profile = profile

    def scalar(self, statement):
        return self.credentials

    def get(self, model, key):
        return self.profile


def test_password_verification_temporary_and_pause():
    now = datetime(2026, 1, 1, tzinfo=UTC)
    account_id = uuid4()
    credentials = AccountCredentials(
        account_id=account_id,
        password_hash=hash_credential("original"),
        question_id=1,
        answer_hash=hash_credential("answer"),
        password_failures=0,
        answer_failures=0,
        temporary_was_blocked=False,
    )
    profile = AccountProfile(account_id=account_id, enabled=True)
    session = SessionStub(credentials, profile)
    assert not matches_credential(credentials.password_hash, "wrong")
    for _ in range(5):
        assert (
            verify_password(session, account_id, "wrong", temporary=False, now=now)
            == AuthenticationResult.INCORRECT
        )
    assert (
        verify_password(session, account_id, "original", temporary=False, now=now)
        == AuthenticationResult.PAUSED
    )
    now += timedelta(minutes=5)
    credentials.temporary_password_hash = hash_credential("TEMP")
    credentials.temporary_password_expires_at = now + timedelta(hours=24)
    assert (
        verify_password(session, account_id, "TEMP", temporary=True, now=now)
        == AuthenticationResult.PASSWORD_CHANGE_REQUIRED
    )
    assert credentials.temporary_password_hash is not None
    assert (
        verify_password(session, account_id, "original", temporary=False, now=now)
        == AuthenticationResult.ACCEPTED
    )
    assert credentials.temporary_password_hash is None
    assert credentials.password_failures == 0


def test_expired_temporary_password_reblocks():
    now = datetime(2026, 1, 2, tzinfo=UTC)
    account_id = uuid4()
    credentials = AccountCredentials(
        account_id=account_id,
        password_hash=hash_credential("original"),
        temporary_password_hash=hash_credential("TEMP"),
        temporary_password_expires_at=now,
        temporary_was_blocked=True,
        temporary_blocked_reason="answer",
        password_failures=0,
        answer_failures=0,
    )
    session = SessionStub(
        credentials, AccountProfile(account_id=account_id, enabled=True)
    )
    assert (
        verify_password(session, account_id, "original", temporary=False, now=now)
        == AuthenticationResult.BLOCKED
    )
    assert credentials.blocked_reason == "answer"


def test_display_name_obeys_profile_choice():
    profile = AccountProfile(username="pseudo", first_name="Alice", last_name="Martin")
    for mode, expected in (
        ("username", "pseudo"),
        ("first_name", "Alice"),
        ("first_last", "Alice Martin"),
        ("last_first", "Martin Alice"),
    ):
        profile.display_format = mode
        assert display_name(profile) == expected


def test_password_failures_persist_after_commit(postgres, tmp_path):  # noqa: F811
    from argparse import Namespace

    import sqlalchemy as sa
    from alembic.config import Config
    from sqlalchemy.orm import Session

    from alembic import command
    from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
    from quiz_engine.preparation.models import (
        Account,
        AccountModerationEvent,
        AccountRole,
    )

    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    settings = DatabaseSettings(schema)
    engine = preparation_engine(url, settings)
    path = tmp_path / "config.ini"
    path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url
    now = datetime(2026, 1, 1, tzinfo=UTC)
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with Session(engine) as session, session.begin():
            account = create_local_account(
                session,
                username="member",
                first_name="Alice",
                last_name="Example",
                email=None,
                password="original",
                question_id=1,
                answer="answer",
            )
            account_id = account.id
        with Session(engine) as session:
            assert find_local_account(session, " MEMBER ").account_id == account_id
            assert find_local_account(session, "unknown") is None
        with Session(engine) as session, session.begin():
            assert (
                resolve_authenticated_account(
                    session, provider="local", subject=str(account_id), now=now
                )
                == account_id
            )
            assert (
                resolve_authenticated_account(
                    session, provider="local", subject="not-a-uuid", now=now
                )
                is None
            )
            assert (
                resolve_authenticated_account(
                    session, provider="external", subject=str(account_id), now=now
                )
                is None
            )
        for _ in range(5):
            with Session(engine) as session, session.begin():
                assert (
                    verify_password(
                        session, account_id, "wrong", temporary=False, now=now
                    )
                    == AuthenticationResult.INCORRECT
                )
        with Session(engine) as session, session.begin():
            assert (
                verify_password(
                    session, account_id, "original", temporary=False, now=now
                )
                == AuthenticationResult.PAUSED
            )
        with Session(engine) as session, session.begin():
            assert (
                verify_password(
                    session,
                    account_id,
                    "original",
                    temporary=False,
                    now=now + timedelta(minutes=5),
                )
                == AuthenticationResult.ACCEPTED
            )
            assert session.get(AccountCredentials, account_id).password_failures == 0
            credentials = session.get(AccountCredentials, account_id)
            credentials.blocked_at = now
            credentials.blocked_reason = "password"
        with Session(engine) as session, session.begin():
            assert (
                resolve_authenticated_account(
                    session, provider="local", subject=str(account_id), now=now
                )
                is None
            )
            credentials = session.get(AccountCredentials, account_id)
            credentials.blocked_at = None
            credentials.blocked_reason = None
        with Session(engine) as session, session.begin():
            assert (
                recover_password(session, account_id, "wrong", "new-password", now=now)
                == AuthenticationResult.INCORRECT
            )
            assert (
                recover_password(session, account_id, "answer", "new-password", now=now)
                == AuthenticationResult.ACCEPTED
            )
        with Session(engine) as session, session.begin():
            assert (
                verify_password(
                    session, account_id, "new-password", temporary=False, now=now
                )
                == AuthenticationResult.ACCEPTED
            )
        with Session(engine) as session, session.begin():
            moderator = Account()
            session.add(moderator)
            session.flush()
            moderator_id = moderator.id
            session.add(AccountRole(account_id=moderator_id, role="moderator"))
            request_recovery(session, account_id)
        with Session(engine) as session, session.begin():
            temporary = moderate_recovery(
                session, account_id, moderator_id, temporary=True, now=now
            )
            assert temporary and len(temporary) == 12
            assert session.query(AccountModerationEvent).count() == 1
        with Session(engine) as session, session.begin():
            assert (
                change_temporary_password(
                    session, account_id, temporary, "final-password", now=now
                )
                == AuthenticationResult.ACCEPTED
            )
        with Session(engine) as session, session.begin():
            assert (
                verify_password(
                    session, account_id, "final-password", temporary=False, now=now
                )
                == AuthenticationResult.ACCEPTED
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
