"""Standalone preparation through the new HTTP boundary."""

import asyncio
import os
import socket
from argparse import Namespace
from dataclasses import replace
from threading import Thread
from uuid import uuid4

import pytest
import sqlalchemy as sa
import uvicorn
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811
from test_preparation_service import ExamplePlugin

from alembic import command
from quiz_engine.app import create_app
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    AccountCredentials,
    AccountProfile,
    AccountRole,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog


@pytest.fixture
def standalone_app(postgres, tmp_path):  # noqa: F811
    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    engine = preparation_engine(url, DatabaseSettings(schema))
    path = tmp_path / "config.ini"
    path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={path}"])
    config.attributes["database_url"] = url
    registry = PreparationRegistry([ExamplePlugin()])
    app = create_app()
    app.state.preparation_engine = engine
    app.state.preparation_registry = registry
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with Session(engine) as db, db.begin():
            synchronize_catalog(db, registry)
        yield app, engine
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )


def moderator(engine):
    with Session(engine) as db, db.begin():
        account_id = db.scalar(
            sa.select(AccountProfile.account_id).where(
                AccountProfile.username == "camille"
            )
        )
        db.add(AccountRole(account_id=account_id, role="moderator"))
    return account_id


def test_standalone_preparation_with_test_plugin(standalone_app):
    app, engine = standalone_app
    transport = ASGITransport(app=app)

    async def verify():
        async with (
            AsyncClient(transport=transport, base_url="https://test") as guest,
            AsyncClient(
                transport=transport,
                base_url="https://test",
                headers={"X-Quiz-Request": "1"},
            ) as client,
        ):
            assert (await guest.get("/api/preparation/games")).status_code == 401
            path = "/api/preparation"
            assert (
                await guest.post(path + "/games", json={"title": "Test"})
            ).status_code == 403
            data = {
                "username": "camille",
                "first_name": "Camille",
                "last_name": "Test",
                "password": "local-test-password",
                "question_id": 1,
                "confirmed_question_id": 1,
                "answer": "vélo",
            }
            response = await client.post(path + "/accounts", json=data)
            assert response.status_code == 201, response.text
            account_id = moderator(engine)
            response = await client.post(
                path + "/login",
                json={"identifier": data["username"], "password": data["password"]},
            )
            assert response.status_code == 200, response.text
            assert "HttpOnly" in response.headers["set-cookie"]
            assert "Secure" in response.headers["set-cookie"]
            assert (await client.get(path + "/me")).json()["moderator"] is True
            assert 'id="moderation"' in (await client.get("/")).text
            assert 'id="moderation"' not in (await guest.get("/")).text
            assert (await guest.get(path + "/moderation/indicators")).status_code == 401
            indicators = await client.get(path + "/moderation/indicators")
            assert indicators.status_code == 200
            assert indicators.json() == {
                "games": 0,
                "pending_stages": 0,
                "recovery_accounts": 0,
                "pending_plugins": 1,
            }
            response = await client.put(
                path + "/plugins/example/validation?validated=true"
            )
            assert response.status_code == 200, response.text

            response = await client.post(path + "/games", json={"title": "Jeu de test"})
            assert response.status_code == 201, response.text
            game_path = path + "/games/" + response.json()["id"]
            body = {"plugin_id": "example", "values": {"title": "Premier panneau"}}
            assert (
                await client.post(game_path + "/stages", json=body)
            ).status_code == 403
            assert (await client.post(game_path + "/lock")).status_code == 200
            response = await client.post(game_path + "/plugins/describe", json=body)
            assert response.json()["fields"][0]["id"] == "title"
            response = await client.post(game_path + "/stages", json=body)
            assert response.status_code == 200, response.text
            assert response.json()["state"] == "valid"
            assert (await client.delete(game_path + "/lock")).status_code == 200
            assert (await client.post(path + "/logout")).status_code == 200

            assert (await client.get(game_path)).status_code == 401
            assert (
                await client.post(
                    path + "/login",
                    json={"identifier": data["username"], "password": data["password"]},
                )
            ).status_code == 200
            reopened = (await client.get(game_path)).json()
            assert reopened["stages"][0]["values"] == body["values"]
            with Session(engine) as db, db.begin():
                db.get(AccountCredentials, account_id).auth_version += 1
            assert (await client.get(game_path)).status_code == 401

            response = await client.post(
                path + "/recover",
                json={
                    "identifier": data["username"],
                    "answer": data["answer"],
                    "new_password": "updated-local-test-password",
                },
            )
            assert response.status_code == 200, response.text
            assert (
                await client.post(
                    path + "/login",
                    json={"identifier": data["username"], "password": data["password"]},
                )
            ).status_code == 401
            assert (
                await client.post(
                    path + "/login",
                    json={
                        "identifier": data["username"],
                        "password": "updated-local-test-password",
                    },
                )
            ).status_code == 200
            assert (await client.get(game_path)).status_code == 200

            # A new plugin version invalidates the previously checked configuration.
            updated = ExamplePlugin()
            old_declaration = updated.get_declaration()
            updated.get_declaration = lambda: replace(old_declaration, version="2")
            registry = PreparationRegistry([updated])
            app.state.preparation_registry = registry
            with Session(engine) as db, db.begin():
                synchronize_catalog(db, registry)
            response = await client.get(game_path)
            assert response.json()["state"] == "needs_attention"
            assert response.json()["stages"][0]["state"] == "pending"
            response = await client.post(path + "/moderation/verify")
            assert response.json() == {"processed": 1, "after": None}
            assert (await client.get(game_path)).json()["state"] == "valid"

            guest.headers["X-Quiz-Request"] = "1"
            second_account = {**data, "username": "sacha", "first_name": "Sacha"}
            assert (
                await guest.post(path + "/accounts", json=second_account)
            ).status_code == 201
            assert (
                await guest.post(
                    path + "/login",
                    json={"identifier": "sacha", "password": data["password"]},
                )
            ).status_code == 200
            assert (await guest.get(game_path)).status_code == 403
            group = await client.post(path + "/groups", json={"name": "Test"})
            assert group.status_code == 201, group.text
            group_id = group.json()["id"]
            assert (
                await client.put(
                    path + f"/groups/{group_id}/members?enabled=true",
                    json={"username": "sacha"},
                )
            ).status_code == 200
            assert (
                await client.put(game_path + f"/groups/{group_id}?permission=read")
            ).status_code == 200
            assert (await guest.get(game_path)).status_code == 200
            assert (await guest.post(game_path + "/lock")).status_code == 403
            assert (
                await client.put(
                    game_path + "/contributors?enabled=true", json={"username": "sacha"}
                )
            ).status_code == 200
            assert (await guest.post(game_path + "/lock")).status_code == 200
            assert (
                await client.put(
                    game_path + "/contributors?enabled=false",
                    json={"username": "sacha"},
                )
            ).status_code == 200
            assert (
                await guest.post(game_path + "/stages", json=body)
            ).status_code == 403
            assert (
                await client.post(game_path + "/transfer", json={"username": "sacha"})
            ).status_code == 200
            assert (await guest.get(game_path)).json()["owner"] is True
            assert (await client.get(game_path)).json()["owner"] is False

    asyncio.run(verify())


@pytest.mark.skipif(
    not os.getenv("QUIZ_PREPARATION_TEST_CHROME"),
    reason="Provide a Chrome binary and install Playwright to run the browser test.",
)
def test_standalone_preparation_in_browser(standalone_app):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    app, engine = standalone_app
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(app, lifespan="off", log_level="error", ws="none")
        )
        thread = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    executable_path=os.environ["QUIZ_PREPARATION_TEST_CHROME"]
                )
                page = browser.new_page(locale="fr-FR")
                page_errors = []
                page.on("pageerror", lambda error: page_errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{port}/preparation")
                page.locator("#menu-open").click()
                page.locator("#navigation").get_by_role(
                    "link", name="Inscription"
                ).click()
                registration = page.locator("#registration")
                for name, value in {
                    "username": "camille",
                    "first_name": "Camille",
                    "last_name": "Test",
                    "password": "local-test-password",
                    "answer": "vélo",
                }.items():
                    registration.locator(f'[name="{name}"]').fill(value)
                registration.get_by_role("button", name="Créer le compte").click()
                page.locator("#message-confirm").click()
                page.get_by_text("Compte créé. Tu peux te connecter.").wait_for()
                moderator(engine)

                login = page.locator("#login")
                login.locator("[name=identifier]").fill("camille")
                login.get_by_role("button", name="Continuer").click()
                login.locator("[name=password]").fill("local-test-password")
                login.get_by_role("button", name="Se connecter").click()

                page.locator(".site-nav-rail").get_by_role(
                    "link", name="Accueil"
                ).click()
                page.locator("#moderation").wait_for()
                page.locator(
                    '[data-moderation-indicator="pending_plugins"]'
                ).get_by_text("1").wait_for()
                page.locator("#moderation").get_by_text("Plugins", exact=True).click()
                page.get_by_role("button", name="Valider", exact=True).click()
                page.get_by_role("button", name="Dévalider").wait_for()
                page.locator(".site-nav-rail").get_by_role("link", name="Jeux").click()
                page.locator("#create-game-open").click()
                page.locator("#creation [name=title]").fill("Jeu du navigateur")
                page.locator("#creation").get_by_role("button", name="Créer").click()
                page.get_by_role("button", name="Configurer une étape").click()
                page.locator("#fields input").fill("Premier panneau")
                page.get_by_role("button", name="Sauvegarder l’étape").click()
                page.get_by_text("Étape sauvegardée.", exact=True).wait_for()

                page.get_by_role("button", name="Retour aux jeux").click()
                page.locator("#game-filters").get_by_role("button", name="Tous").click()
                page.get_by_role("button", name="Jeu du navigateur", exact=True).click()
                page.locator("#stage-list").get_by_role(
                    "button", name="Modifier"
                ).click()
                assert page.locator("#fields input").input_value() == "Premier panneau"
                page.get_by_label("Sauvegarde automatique des étapes").check()
                with page.expect_response(
                    lambda response: "/stages/" in response.url
                    and response.request.method == "PUT"
                    and response.ok
                ):
                    page.locator("#fields input").fill("Version automatique")
                page.get_by_text("Étape sauvegardée.", exact=True).wait_for()
                page.reload()
                page.locator("#game-filters").get_by_role("button", name="Tous").click()
                page.get_by_role("button", name="Jeu du navigateur", exact=True).click()
                page.locator("#stage-list").get_by_role(
                    "button", name="Modifier"
                ).click()
                assert page.get_by_label(
                    "Sauvegarde automatique des étapes"
                ).is_checked()
                assert (
                    page.locator("#fields input").input_value() == "Version automatique"
                )
                page.get_by_role("button", name="Retour aux jeux").click()
                page.set_viewport_size({"width": 390, "height": 844})
                page.locator("#menu-open").click()
                page.locator("#navigation").get_by_role("link", name="Sessions").click()
                page.wait_for_url("**/sessions")
                assert (
                    page.locator(".site-nav-rail [aria-current]").get_attribute(
                        "aria-label"
                    )
                    == "Sessions"
                )
                page.locator("#menu-open").click()
                page.locator("#navigation").get_by_role(
                    "link", name="Déconnexion"
                ).click()
                page.locator("#message-cancel").click()
                assert page.locator("#rail-account").is_visible()
                page.locator("#rail-account [data-logout]").click()
                page.locator("#message-confirm").click()
                page.locator("#rail-guest").wait_for()
                assert page.evaluate(
                    "document.documentElement.scrollWidth === innerWidth"
                )
                assert not page_errors
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=10)
