"""Account retention and maintenance on PostgreSQL."""

from argparse import Namespace
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811

from alembic import command
from quiz_engine.preparation.account_maintenance import maintain_local_accounts
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    Account,
    AccountCredentials,
    AccountIdentity,
    AccountModerationEvent,
    Game,
)


@pytest.mark.parametrize("retention_days", [3, 62])
def test_maintenance_handles_expiry_and_cascades(
    postgres,  # noqa: F811
    tmp_path,
    retention_days,
):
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
    now = datetime.now(UTC)
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with Session(engine) as session, session.begin():
            old, recent, temporary = Account(), Account(), Account()
            external = Account()
            session.add_all([old, recent, temporary, external])
            session.flush()
            ids = old.id, recent.id, temporary.id, external.id
            session.add(
                AccountIdentity(
                    provider="oidc", subject="external-user", account_id=external.id
                )
            )
            for account, blocked_at in (
                (old, now - timedelta(days=retention_days + 1)),
                (recent, now - timedelta(days=retention_days - 1)),
                (temporary, None),
                (external, now - timedelta(days=retention_days + 1)),
            ):
                session.add(
                    AccountCredentials(
                        account_id=account.id,
                        password_hash="hash",
                        question_id=1,
                        answer_hash="hash",
                        blocked_at=blocked_at,
                        blocked_reason="password" if blocked_at else None,
                        temporary_password_hash="temporary"
                        if account is temporary
                        else None,
                        temporary_password_expires_at=(
                            now - timedelta(hours=1) if account is temporary else None
                        ),
                        temporary_was_blocked=account is temporary,
                        temporary_blocked_reason="answer"
                        if account is temporary
                        else None,
                    )
                )
            session.add(Game(owner_id=old.id, title="Deleted with owner"))
            session.add(
                AccountModerationEvent(
                    account_id=recent.id,
                    created_at=now - timedelta(days=100),
                    temporary_password=False,
                )
            )
        with Session(engine) as session, session.begin():
            maintain_local_accounts(
                session, settings=settings, blocked_retention_days=retention_days
            )
        with Session(engine) as session:
            assert session.get(Account, ids[0]) is None
            assert session.get(Account, ids[1]) is not None
            assert session.get(Account, ids[3]) is not None
            temporary_credentials = session.get(AccountCredentials, ids[2])
            assert temporary_credentials.blocked_reason == "answer"
            assert temporary_credentials.blocked_at == now - timedelta(hours=1)
            assert temporary_credentials.temporary_password_hash is None
            assert session.scalar(sa.select(sa.func.count()).select_from(Game)) == 0
            assert (
                session.scalar(
                    sa.select(sa.func.count()).select_from(AccountModerationEvent)
                )
                == 0
            )
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )


@pytest.mark.parametrize("value", ["0", "-1", "36501", "not-a-number"])
def test_invalid_retention_configuration_fails_startup(tmp_path, monkeypatch, value):
    from quiz_engine.app import create_app

    (tmp_path / "config.ini").write_text(
        f"[accounts]\nblocked_retention_days={value}\n"
    )
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError):
        create_app()


def test_retention_configuration_is_loaded(tmp_path, monkeypatch):
    from quiz_engine.app import create_app

    (tmp_path / "config.ini").write_text("[accounts]\nblocked_retention_days=17\n")
    monkeypatch.chdir(tmp_path)
    assert create_app().state.blocked_retention_days == 17


@pytest.mark.parametrize("groups", ["local", "shared"])
def test_maintenance_rejects_shared_users_before_accessing_database(groups):
    from unittest.mock import Mock

    session = Mock()
    with pytest.raises(ValueError, match="standalone"):
        maintain_local_accounts(
            session, settings=DatabaseSettings("test", users="shared", groups=groups)
        )
    session.assert_not_called()
    session.scalar.assert_not_called()
