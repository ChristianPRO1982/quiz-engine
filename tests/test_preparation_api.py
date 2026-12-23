"""Game endpoints use the authenticated account, never a client-provided owner."""

import asyncio
from argparse import Namespace
from datetime import UTC, datetime
from uuid import UUID, uuid4

import httpx
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811
from test_preparation_service import ExamplePlugin

from alembic import command
from quiz_engine.app import create_app
from quiz_engine.preparation.accounts import create_local_account
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    AccountCredentials,
    AccountRole,
    PluginCatalog,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog


def test_games_api_authentication_and_blocked_account(postgres, tmp_path, monkeypatch):  # noqa: F811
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
    monkeypatch.setenv("AUTH_MODE", "dev")
    monkeypatch.setenv("SESSION_SECRET_KEY", "test-session-secret")
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        app = create_app()
        app.state.preparation_registry = PreparationRegistry([ExamplePlugin()])
        with Session(engine) as session, session.begin():
            synchronize_catalog(session, app.state.preparation_registry)
            session.get(PluginCatalog, "example").validated = True
        app.state.preparation_engine = engine
        app.state.preparation_database_settings = settings

        async def exercise():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as client:
                assert (await client.get("/api/preparation/games")).status_code == 401
                registration = {
                    "username": "alice",
                    "first_name": "Alice",
                    "last_name": "Example",
                    "password": "password",
                    "question_id": 1,
                    "confirmed_question_id": 1,
                    "answer": "answer",
                }
                headers = {"X-Requested-With": "XMLHttpRequest"}
                assert (
                    await client.post(
                        "/api/preparation/accounts",
                        json={**registration, "confirmed_question_id": 2},
                        headers=headers,
                    )
                ).status_code == 422
                response = await client.post(
                    "/api/preparation/accounts", json=registration, headers=headers
                )
                assert response.status_code == 201
                account_id = UUID(response.json()["id"])
                identify = await client.post(
                    "/api/preparation/identify",
                    json={"identifier": "ALICE"},
                    headers=headers,
                )
                assert identify.json() == {"status": "found", "temporary": False}
                question = await client.post(
                    "/api/preparation/recovery/question",
                    json={"identifier": "alice"},
                    headers=headers,
                )
                assert question.json() == {"status": "found", "question_id": 1}
                recovery = {
                    "identifier": "alice",
                    "answer": "wrong",
                    "new_password": "new-password",
                }
                response = await client.post(
                    "/api/preparation/recovery/password",
                    json=recovery,
                    headers=headers,
                )
                assert response.json() == {"status": "incorrect"}
                response = await client.post(
                    "/api/preparation/recovery/password",
                    json={**recovery, "answer": "answer"},
                    headers=headers,
                )
                assert response.json() == {"status": "accepted"}
                assert (
                    await client.post(
                        "/api/preparation/recovery/request",
                        json={"identifier": "alice"},
                        headers=headers,
                    )
                ).status_code == 204
                login = await client.post(
                    "/api/preparation/login",
                    json={"identifier": "ALICE", "password": "new-password"},
                    headers=headers,
                )
                assert login.json() == {"status": "accepted"}
                assert (
                    await client.get("/api/preparation/moderation/accounts")
                ).status_code == 403
                assert (
                    await client.get("/api/preparation/moderation/count")
                ).status_code == 403
                with Session(engine) as session, session.begin():
                    moderator = create_local_account(
                        session,
                        username="moderator",
                        first_name="Mod",
                        last_name="User",
                        email=None,
                        password="moderator-password",
                        question_id=1,
                        answer="answer",
                    )
                    session.add(AccountRole(account_id=moderator.id, role="moderator"))
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=app), base_url="http://test"
                ) as moderator_client:
                    assert (
                        await moderator_client.post(
                            "/api/preparation/login",
                            json={
                                "identifier": "moderator",
                                "password": "moderator-password",
                            },
                            headers=headers,
                        )
                    ).json() == {"status": "accepted"}
                    listing = await moderator_client.get(
                        "/api/preparation/moderation/accounts"
                    )
                    assert listing.status_code == 200
                    assert listing.headers["cache-control"] == "no-store"
                    assert listing.json()[0]["id"] == str(account_id)
                    assert "email" not in listing.json()[0]
                    assert (
                        await moderator_client.get("/api/preparation/moderation/count")
                    ).json() == {"blocked": 0, "requests": 1}
                    result = await moderator_client.post(
                        f"/api/preparation/moderation/accounts/{account_id}/resolve",
                        json={"temporary": False},
                        headers=headers,
                    )
                    assert result.json() == {"temporary_password": None}
                    assert (
                        await moderator_client.get(
                            "/api/preparation/moderation/accounts"
                        )
                    ).json() == []
                assert (
                    await client.post(
                        "/api/preparation/login",
                        json={"identifier": "alice", "password": "new-password"},
                        headers=headers,
                    )
                ).json() == {"status": "accepted"}
                assert (await client.get("/preparation")).status_code == 200
                assert (
                    await client.post("/api/preparation/games", json={"title": "Game"})
                ).status_code == 403
                created = await client.post(
                    "/api/preparation/games",
                    json={"title": "Game"},
                    headers={"X-Requested-With": "XMLHttpRequest"},
                )
                assert created.status_code == 201
                assert (await client.get("/api/preparation/games")).json() == [
                    created.json()
                ]
                game_id = created.json()["id"]
                stage_url = f"/api/preparation/games/{game_id}/stages"
                headers = {"X-Requested-With": "XMLHttpRequest"}
                assert (
                    await client.post(
                        stage_url,
                        json={"plugin_id": "example", "values": {"title": "First"}},
                        headers=headers,
                    )
                ).status_code == 403
                assert (
                    await client.post(
                        f"/api/preparation/games/{game_id}/lock", headers=headers
                    )
                ).status_code == 200
                stage = await client.post(
                    stage_url,
                    json={"plugin_id": "example", "values": {"title": "First"}},
                    headers=headers,
                )
                assert stage.status_code == 201
                assert stage.json()["verification_state"] == "valid"
                plugins = await client.get("/api/preparation/plugins")
                assert plugins.json()[0]["id"] == "example"
                description = await client.get(
                    f"{stage_url}/{stage.json()['id']}/description"
                )
                assert description.json()["fields"][0]["id"] == "title"
                second = await client.post(
                    stage_url,
                    json={"plugin_id": "example", "values": {"title": "Second"}},
                    headers=headers,
                )
                assert second.status_code == 201
                assert (
                    await client.put(
                        f"/api/preparation/games/{game_id}/stage-order",
                        json={"stage_ids": [second.json()["id"], stage.json()["id"]]},
                        headers=headers,
                    )
                ).status_code == 204
                game = await client.get(f"/api/preparation/games/{game_id}")
                assert [item["id"] for item in game.json()["stages"]] == [
                    second.json()["id"],
                    stage.json()["id"],
                ]
                assert (
                    await client.delete(
                        f"{stage_url}/{stage.json()['id']}", headers=headers
                    )
                ).status_code == 204
                assert (
                    await client.delete(
                        f"/api/preparation/games/{game_id}/lock", headers=headers
                    )
                ).status_code == 204
                with Session(engine) as session, session.begin():
                    credentials = session.get(AccountCredentials, account_id)
                    credentials.auth_version += 1
                assert (await client.get("/api/preparation/games")).status_code == 401
                assert (
                    await client.post("/api/preparation/logout", headers=headers)
                ).status_code == 204
                login = await client.post(
                    "/api/preparation/login",
                    json={"identifier": "alice", "password": "new-password"},
                    headers=headers,
                )
                assert login.json() == {"status": "accepted"}
                with Session(engine) as session, session.begin():
                    credentials = session.get(AccountCredentials, account_id)
                    credentials.blocked_at = datetime.now(UTC)
                    credentials.blocked_reason = "password"
                assert (await client.get("/api/preparation/games")).status_code == 401

        asyncio.run(exercise())
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
