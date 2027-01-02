"""Standalone preparation through the new HTTP boundary."""

import asyncio
import os
import socket
from argparse import Namespace
from contextlib import AsyncExitStack
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from threading import Thread
from uuid import UUID, uuid4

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

            response = await client.post(
                path + "/games", json={"title": "Jeu de test", "is_public": False}
            )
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

            assert (await client.get(game_path)).status_code == 403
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
            assert (await client.get(game_path)).status_code == 403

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

            # A compatible update retains the checked configuration and is non-blocking.
            updated = ExamplePlugin()
            old_declaration = updated.get_declaration()
            updated.get_declaration = lambda: replace(old_declaration, version="1.0.1")
            registry = PreparationRegistry([updated])
            app.state.preparation_registry = registry
            with Session(engine) as db, db.begin():
                synchronize_catalog(db, registry)
            game_after_update = (await client.get(game_path)).json()
            assert game_after_update["plugin_compatibility_allows_launch"] is True
            pending = game_after_update["stages"][0]
            assert pending["state"] == "pending"
            assert pending["compatibility_blocking"] is False
            assert pending["values"] == body["values"]

            # A major update blocks until the configuration is verified again.
            updated.get_declaration = lambda: replace(old_declaration, version="2.0.0")
            registry = PreparationRegistry([updated])
            app.state.preparation_registry = registry
            with Session(engine) as db, db.begin():
                synchronize_catalog(db, registry)
            response = await client.get(game_path)
            assert response.json()["state"] == "needs_attention"
            assert response.json()["plugin_compatibility_allows_launch"] is False
            assert response.json()["stages"][0]["state"] == "pending"
            assert response.json()["stages"][0]["compatibility_blocking"] is True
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
            ).status_code == 422
            assert (
                await client.put(
                    game_path + "/contributors?enabled=true&permission=read",
                    json={"username": "sacha"},
                )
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
            transfer = await client.post(
                game_path + "/transfer", json={"username": "sacha"}
            )
            assert transfer.status_code == 202
            assert (await client.get(game_path)).json()["owner"] is True
            accept = game_path + f"/transfer/{transfer.json()['id']}/accept"
            assert (await client.post(accept)).status_code == 403
            assert (await guest.post(accept)).status_code == 204
            assert (await guest.get(game_path)).json()["owner"] is True
            assert (await client.get(game_path)).json()["owner"] is False

    asyncio.run(verify())


def test_editorial_permissions_and_pending_transfers(standalone_app):
    app, engine = standalone_app
    api = "/api/preparation"

    async def verify():
        async with AsyncExitStack() as stack:

            async def client_for(name=None):
                client = await stack.enter_async_context(
                    AsyncClient(
                        transport=ASGITransport(app=app),
                        base_url="https://test",
                        headers={"X-Quiz-Request": "1"},
                    )
                )
                if name is not None:
                    credentials = {"password": "local-test-password"}
                    registered = await client.post(
                        api + "/accounts",
                        json={
                            **credentials,
                            "username": name,
                            "first_name": name,
                            "last_name": "Test",
                            "question_id": 1,
                            "confirmed_question_id": 1,
                            "answer": "test",
                        },
                    )
                    assert registered.status_code == 201, registered.text
                    assert (
                        await client.post(
                            api + "/login", json={**credentials, "identifier": name}
                        )
                    ).status_code == 200
                return client

            first = await client_for("first")
            second = await client_for("second")
            member = await client_for("member")
            invited = await client_for("invited")
            observer = await client_for("observer")
            staff = await client_for("camille")
            guest = await client_for()
            moderator(engine)

            group = (await first.post(api + "/groups", json={"name": "Owners"})).json()[
                "id"
            ]
            read_group = (
                await invited.post(api + "/groups", json={"name": "Readers"})
            ).json()["id"]
            write_group = (
                await invited.post(api + "/groups", json={"name": "Editors"})
            ).json()["id"]
            for name in ("member", "second"):
                assert (
                    await first.put(
                        api + f"/groups/{group}/members?enabled=true",
                        json={"username": name},
                    )
                ).status_code == 200
            assert (
                await invited.put(
                    api + f"/groups/{read_group}/members?enabled=true",
                    json={"username": "observer"},
                )
            ).status_code == 200
            assert (
                await first.put(
                    api + f"/groups/{group}/members?enabled=true&administer=true",
                    json={"username": "second"},
                )
            ).status_code == 200

            created = await member.post(
                api + "/games", json={"title": "Collectif", "owner_group_id": group}
            )
            assert created.status_code == 201
            game = api + "/games/" + created.json()["id"]
            assert (await guest.get(game)).json()["can_edit"] is False
            assert (await guest.post(game + "/lock")).status_code == 401
            assert (
                await member.patch(game + "/governance", json={"is_public": False})
            ).status_code == 403
            assert (
                await second.patch(game + "/governance", json={"is_public": False})
            ).status_code == 204
            assert (await guest.get(game)).status_code == 403
            assert (await member.get(game)).json()["can_edit"] is True
            assert (await invited.get(game)).status_code == 403

            assert (
                await first.put(
                    game + "/group-sharing",
                    json={
                        "name": "Readers",
                        "permission": "read",
                    },
                )
            ).status_code == 200
            assert (await invited.get(game)).json()["can_edit"] is False
            assert (await observer.get(game)).json()["can_edit"] is False
            assert (
                await second.put(game + f"/groups/{write_group}?permission=contribute")
            ).status_code == 200
            assert (await invited.get(game)).json()["can_edit"] is True
            assert (await invited.post(game + "/lock")).status_code == 200
            assert (
                await invited.put(game + f"/groups/{read_group}?permission=none")
            ).status_code == 403
            assert (
                await staff.put(game + f"/groups/{read_group}?permission=none")
            ).status_code == 403

            assert (
                await first.patch(
                    game + "/governance", json={"editorially_validated": True}
                )
            ).status_code == 204
            for collaborator in (member, invited):
                view = (await collaborator.get(game)).json()
                assert (
                    view["editorially_validated"]
                    and not view["can_edit"]
                    and not view["owner"]
                )
                assert (await collaborator.post(game + "/lock")).status_code == 403
                assert (
                    await collaborator.put(game + "/stage-order", json=[])
                ).status_code == 403
                assert (await collaborator.delete(game)).status_code == 403
            for administrator in (first, second, staff):
                assert (await administrator.get(game)).json()["can_edit"] is True
            assert (await second.post(game + "/lock")).status_code == 200
            assert (await second.delete(game + "/lock")).status_code == 200
            assert (
                await second.put(game + f"/groups/{read_group}?permission=none")
            ).status_code == 200
            assert (await observer.get(game)).status_code == 403
            assert (
                await first.patch(
                    game + "/governance", json={"editorially_validated": False}
                )
            ).status_code == 204
            assert (await invited.get(game)).json()["can_edit"] is True

            created = await member.post(
                api + "/games", json={"title": "Surprise", "is_public": False}
            )
            individual = api + "/games/" + created.json()["id"]
            grant = individual + "/contributors"
            assert (
                await member.put(
                    grant + "?enabled=true&permission=read",
                    json={"username": "observer"},
                )
            ).status_code == 200
            assert (await observer.get(individual)).json()["can_edit"] is False
            transfer_path = individual + "/transfer"
            target = {"group_name": "Owners"}

            async def submit_transfer(permission):
                preview = await member.post(transfer_path + "/preview", json=target)
                assert preview.status_code == 200
                impact = preview.json()
                assert impact["group_id"] == group
                assert len(impact["shares"]) == 1
                assert impact["shares"][0]["name"] == "observer"
                assert impact["shares"][0]["permission"] == permission
                pending = await member.post(
                    transfer_path, json={**target, "confirmed_impact": impact}
                )
                assert pending.status_code == 202
                return transfer_path + "/" + pending.json()["id"]

            assert (await member.post(transfer_path, json=target)).status_code == 409
            pending_path = await submit_transfer("read")
            assert (await member.get(individual)).json()["owner"] is True
            assert (await observer.get(individual)).status_code == 200
            assert (await first.get(individual)).status_code == 403
            assert (await member.post(pending_path + "/accept")).status_code == 403
            assert (await first.delete(pending_path)).status_code == 403
            assert (await member.delete(pending_path)).status_code == 204
            assert (await observer.get(individual)).status_code == 200

            second_request = await submit_transfer("read")
            assert (await first.post(pending_path + "/accept")).status_code == 404
            accept = second_request + "/accept"
            received = (await second.get(api + "/transfers")).json()[0]
            assert received["can_accept"] and received["shares_to_remove"] == 1
            assert (await second.post(accept)).status_code == 409

            assert (
                await member.put(grant + "?enabled=true", json={"username": "observer"})
            ).status_code == 200
            assert (
                await second.post(accept + "?confirm_removals=true")
            ).status_code == 409
            assert (await observer.get(individual)).json()["can_edit"] is True
            assert (await member.delete(second_request)).status_code == 204

            third_request = await submit_transfer("contribute")
            assert (await observer.get(individual)).json()["can_edit"] is True
            assert (
                await second.post(third_request + "/accept?confirm_removals=true")
            ).status_code == 204
            assert (await second.get(individual + "/sharing")).json()["people"] == []
            view = (await member.get(individual)).json()
            assert (
                view["owner_group_id"] == group
                and not view["owner"]
                and not view["is_public"]
            )
            assert (await first.get(individual)).json()["owner"] is True
            assert (await observer.get(individual)).status_code == 403
            assert (await first.get(api + "/transfers")).json() == []

    asyncio.run(verify())


@pytest.mark.skipif(
    not os.getenv("QUIZ_PREPARATION_TEST_CHROME"),
    reason="Provide a Chrome binary and install Playwright to run the browser test.",
)
def test_standalone_preparation_in_browser(standalone_app):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    expect = pytest.importorskip("playwright.sync_api").expect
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
                with page.expect_response(
                    lambda response: response.url.endswith("/api/preparation/login")
                ) as login_response:
                    login.get_by_role("button", name="Se connecter").click()
                assert login_response.value.ok
                page.locator("#rail-account").wait_for()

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
                page.locator("#stage-heading").wait_for()
                assert page.get_by_label("Title").count() == 1
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                page.set_viewport_size({"width": 1280, "height": 720})
                page.locator("#fields input").fill("bad")
                page.get_by_role("button", name="Sauvegarder l’étape").click()
                page.locator("#field-errors a").wait_for()
                assert (
                    page.locator("#fields input").get_attribute("aria-invalid")
                    == "true"
                )
                assert (
                    page.locator("#field-errors a").get_attribute("href")
                    == "#stage-field-title"
                )
                page.locator("#fields input").fill("Premier panneau")
                page.get_by_role("button", name="Sauvegarder l’étape").click()
                page.get_by_text("Étape sauvegardée.", exact=True).wait_for()

                page.get_by_role("button", name="Vue d’ensemble").click()
                assert page.locator("#game-overview").is_visible()
                assert page.locator("#overview-stages li").count() == 1
                assert page.locator("#overview-title").evaluate(
                    "node => document.activeElement === node"
                )
                page.locator("#stage-list").get_by_role(
                    "button", name="Modifier"
                ).click()
                page.locator("#stage-heading").wait_for()
                assert page.locator('#stage-list [aria-current="step"]').count() == 1
                page.evaluate(
                    "window.realNow = Date.now; "
                    "Date.now = () => window.realNow() + 7200000"
                )
                page.get_by_role("button", name="Reprendre la modification").wait_for()
                assert page.locator("#fields input").is_disabled()
                page.evaluate("Date.now = window.realNow")
                page.get_by_role("button", name="Reprendre la modification").click()
                assert page.locator("#fields input").input_value() == "Premier panneau"
                expect(page.locator("#fields input")).to_be_enabled()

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
                guest = browser.new_page(locale="fr-FR")
                guest.goto(f"http://127.0.0.1:{port}/preparation")
                guest.get_by_role(
                    "button", name="Jeu du navigateur", exact=True
                ).click()
                guest.locator("#stage-list").get_by_role(
                    "button", name="Example"
                ).click()
                assert (
                    guest.locator("#fields input").input_value()
                    == "Version automatique"
                )
                assert guest.locator("#fields input").is_disabled()
                assert guest.locator("#contributors-panel").is_hidden()
                guest.close()

                page.get_by_role("button", name="Jeu du navigateur", exact=True).click()
                page.get_by_text("Droits et propriété", exact=True).click()
                page.locator("#game-governance select").select_option("false")
                page.locator("#game-governance input[type=checkbox]").check()
                page.locator("#game-governance button").click()
                page.locator("#game-access").get_by_text(
                    "Privé · Jeu validé"
                ).wait_for()
                registered_group = page.request.post(
                    f"http://127.0.0.1:{port}/api/preparation/groups",
                    headers={"X-Quiz-Request": "1"},
                    data={"name": "Groupe navigateur"},
                )
                assert registered_group.status == 201
                invited_account = page.request.post(
                    f"http://127.0.0.1:{port}/api/preparation/accounts",
                    headers={"X-Quiz-Request": "1"},
                    data={
                        "username": "lecteur",
                        "first_name": "Lecteur",
                        "last_name": "Test",
                        "password": "local-test-password",
                        "question_id": 1,
                        "confirmed_question_id": 1,
                        "answer": "test",
                    },
                )
                assert invited_account.status == 201
                page.locator("#contributors input").fill("lecteur")
                page.locator("#contributors select").select_option("read")
                page.locator("#contributors button").click()
                page.locator("#existing-shares").get_by_text(
                    "lecteur · Lecture seule"
                ).wait_for()
                page.locator("#game-transfer-group input").fill("Groupe navigateur")
                page.locator("#game-transfer-group button").click()
                page.locator("#message-text").get_by_text(
                    "Personne · lecteur · Lecture seule", exact=False
                ).wait_for()
                page.locator("#message-confirm").click()
                page.get_by_role("button", name="Accepter le transfert").click()
                page.locator("#message-text").get_by_text(
                    "Droits de partage supprimés définitivement à l’acceptation : 1",
                    exact=False,
                ).wait_for()
                page.locator("#message-confirm").click()
                page.get_by_text("Propriété transférée.", exact=True).wait_for()
                assert page.get_by_role(
                    "button", name="Accepter le transfert"
                ).is_hidden()

                partner = page.request.post(
                    f"http://127.0.0.1:{port}/api/preparation/groups",
                    headers={"X-Quiz-Request": "1"},
                    data={"name": "Groupe partenaire"},
                )
                assert partner.status == 201
                page.get_by_role("button", name="Jeu du navigateur", exact=True).click()
                rights = page.locator("#contributors-panel")
                rights.wait_for()
                if rights.get_attribute("open") is None:
                    rights.locator("summary").click()
                sharing = page.locator("#group-access")
                sharing.get_by_label("Nom du groupe").fill("Groupe partenaire")
                sharing.get_by_label("Droit").select_option("contribute")
                sharing.get_by_role("button").click()
                share = page.locator("#existing-shares").get_by_role("listitem")
                share.get_by_text("Groupe partenaire · Modification").wait_for()
                share.get_by_role("button", name="Retirer le droit").click()
                share.wait_for(state="detached")
                page.get_by_role("button", name="Supprimer le jeu").click()
                page.locator("#message-confirm").click()
                page.get_by_text("Aucun jeu dans cette liste.").wait_for()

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


def test_multiple_timer_defaults_and_saved_values(standalone_app):
    from quiz_engine.contracts.preparation import (
        ConfigurationDescription,
        ConfigurationField,
        ConfigurationValidation,
    )

    app, engine = standalone_app

    class TimerPlugin(ExamplePlugin):
        def get_declaration(self):
            declaration = super().get_declaration()
            return replace(
                declaration,
                family="interactive_activity",
                configuration=ConfigurationDescription(
                    (
                        ConfigurationField(
                            "intro", "Intro", "canonical", option="timer"
                        ),
                        ConfigurationField(
                            "answer",
                            "Réponse",
                            "canonical",
                            option="timer",
                            allows_answer_changes=True,
                            advances_when_all_answered=True,
                        ),
                    )
                ),
            )

        def validate_configuration(self, configuration):
            return ConfigurationValidation()

    registry = PreparationRegistry([TimerPlugin()])
    app.state.preparation_registry = registry
    with Session(engine) as db, db.begin():
        synchronize_catalog(db, registry)
        from quiz_engine.preparation.models import PluginCatalog

        db.get(PluginCatalog, "example").validated = True

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="https://test",
            headers={"X-Quiz-Request": "1"},
        ) as client:
            path = "/api/preparation"
            data = {
                "username": "timertest",
                "first_name": "Timer",
                "last_name": "Test",
                "password": "local-test-password",
                "question_id": 1,
                "confirmed_question_id": 1,
                "answer": "vélo",
            }
            assert (await client.post(path + "/accounts", json=data)).status_code == 201
            assert (
                await client.post(
                    path + "/login",
                    json={"identifier": data["username"], "password": data["password"]},
                )
            ).status_code == 200
            response = await client.post(path + "/games", json={"title": "Timers"})
            assert response.status_code == 201
            game_path = path + "/games/" + response.json()["id"]
            assert (await client.post(game_path + "/lock")).status_code == 200
            body = {"plugin_id": "example", "values": {}}
            response = await client.post(game_path + "/plugins/describe", json=body)
            assert response.status_code == 200, response.text
            values = response.json()["values"]
            assert values["intro"] == {
                "enabled": True,
                "duration_seconds": 30,
                "buffer_seconds": 0,
            }
            assert values["answer"] == {
                "enabled": True,
                "duration_seconds": 30,
                "buffer_seconds": 5,
            }
            values["intro"].update(enabled=False, duration_seconds=42, buffer_seconds=2)
            values["answer"].update(duration_seconds=15, buffer_seconds=7)
            body["values"] = values
            saved = await client.post(game_path + "/stages", json=body)
            assert saved.status_code == 200, saved.text
            assert saved.json()["values"] == values
            response = await client.post(game_path + "/plugins/describe", json=body)
            assert response.json()["values"] == values
            reopened = await client.get(game_path)
            assert reopened.json()["stages"][0]["values"] == values
            settings = reopened.json()["settings"]
            for mode in (
                "game",
                "game_final",
                "assessment",
                "assessment_final",
                "exam",
            ):
                settings["game_mode"] = mode
                changed = await client.patch(game_path, json=settings)
                assert changed.status_code == 200, changed.text
                described = await client.post(
                    game_path + "/plugins/describe",
                    json={"plugin_id": "example", "values": {}},
                )
                assert described.status_code == 200, described.text
                assert described.json()["values"]["answer"]["enabled"] is (
                    mode != "exam"
                )
                assert changed.json()["stages"][0]["values"] == values
            direct = await client.post(
                game_path + "/stages",
                json={"plugin_id": "example", "values": {}},
            )
            assert direct.status_code == 200, direct.text
            assert direct.json()["values"]["answer"] == {
                "enabled": False,
                "duration_seconds": 30,
                "buffer_seconds": 5,
            }

    asyncio.run(verify())


@pytest.mark.skipif(
    not os.getenv("QUIZ_PREPARATION_TEST_CHROME"),
    reason="Provide a Chrome binary and install Playwright to run the browser test.",
)
def test_account_recovery_profile_and_moderation_in_browser(standalone_app):
    sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    expect = pytest.importorskip("playwright.sync_api").expect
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
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                base = f"http://127.0.0.1:{port}"
                api = base + "/api/preparation"
                for name in ("camille", "sacha"):
                    response = page.request.post(
                        api + "/accounts",
                        headers={"X-Quiz-Request": "1"},
                        data={
                            "username": name,
                            "first_name": name.title(),
                            "last_name": "Test",
                            "password": "local-test-password",
                            "question_id": 1,
                            "confirmed_question_id": 1,
                            "answer": "vélo",
                        },
                    )
                    assert response.status == 201
                moderator(engine)

                def login(name, password):
                    page.goto(base + "/account")
                    form = page.locator("#login")
                    form.locator("[name=identifier]").fill(name)
                    page.locator("#identify").click()
                    form.locator("[name=password]").fill(password)
                    form.get_by_role("button", name="Se connecter").click()
                    page.locator("#connected").wait_for()

                def logout():
                    page.locator("#rail-account [data-logout]").click()
                    page.locator("#message-confirm").click()
                    page.locator("#rail-guest").wait_for()

                login("sacha", "local-test-password")
                page.locator("#profile-panel summary").click()
                profile = page.locator("#profile")
                expect(profile.locator("[name=first_name]")).to_have_value("Sacha")
                profile.locator("[name=first_name]").fill("Sacha modifié")
                profile.get_by_role("button").click()
                page.get_by_text("Profil enregistré.").wait_for()
                page.reload()
                page.locator("#profile-panel summary").click()
                expect(profile.locator("[name=first_name]")).to_have_value(
                    "Sacha modifié"
                )
                secret = page.locator("#secret-question")
                secret.locator("[name=question_id]").select_option("2")
                secret.locator("[name=answer]").fill("Paris")
                secret.locator("[name=confirmed_answer]").fill("erreur")
                secret.get_by_role("button").click()
                page.get_by_text("Vérifie les informations du formulaire.").wait_for()
                secret.locator("[name=confirmed_answer]").fill("Paris")
                secret.get_by_role("button").click()
                page.get_by_text("Question secrète modifiée.").wait_for()
                logout()

                page.goto(base + "/account")
                page.get_by_text("Mot de passe oublié", exact=True).click()
                lookup = page.locator("#recovery-lookup")
                lookup.locator("[name=identifier]").fill("sacha")
                lookup.get_by_role("button", name="Retrouver ma question").click()
                page.locator("#recovery-question").get_by_text(
                    "Dans quelle ville es-tu né ?"
                ).wait_for()
                recovery = page.locator("#recovery")
                recovery.locator("[name=answer]").fill("erreur")
                recovery.locator("[name=new_password]").fill("nouveau-mot-de-passe")
                recovery.get_by_role("button").click()
                page.get_by_text(
                    "La réponse est incorrecte ou le compte est indisponible."
                ).wait_for()
                recovery.locator("[name=answer]").fill("Paris")
                recovery.get_by_role("button").click()
                page.get_by_text(
                    "Mot de passe modifié. Tu peux te connecter."
                ).wait_for()
                lookup.get_by_role("button", name="Demander de l’aide").click()
                page.get_by_text(
                    "La demande a été transmise si ce compte est disponible."
                ).wait_for()

                app.state.blocked_retention_days = 10
                with Session(engine) as db, db.begin():
                    account_id = db.scalar(
                        sa.select(AccountProfile.account_id).where(
                            AccountProfile.username == "sacha"
                        )
                    )
                    credentials = db.get(AccountCredentials, account_id)
                    credentials.blocked_at = datetime.now(UTC) - timedelta(days=2)
                    credentials.blocked_reason = "answer"

                login("camille", "local-test-password")
                page.goto(base + "/")
                page.locator("#moderation").wait_for()
                page.get_by_text("Rôles", exact=True).click()
                page.locator("#moderator-role [name=username]").fill("sacha")
                page.locator("#moderator-role button").click()
                page.locator("#message-confirm").click()
                page.get_by_text("Rôle attribué.").wait_for()
                page.get_by_text("Récupération des comptes", exact=True).click()
                row = page.locator("#moderation-recovery li").filter(has_text="sacha")
                assert row.locator("progress").evaluate("node => node.max") == 864000000
                assert "8 j" in row.inner_text()
                from quiz_engine.preparation.models import AccountIdentity

                with Session(engine) as db, db.begin():
                    db.add(
                        AccountIdentity(
                            provider="oidc", subject="sacha", account_id=account_id
                        )
                    )
                queue = page.request.get(api + "/moderation/recovery").json()
                assert (
                    next(item for item in queue if item["username"] == "sacha")[
                        "deletion_deadline"
                    ]
                    is None
                )
                with Session(engine) as db, db.begin():
                    db.delete(db.get(AccountIdentity, ("oidc", "sacha")))
                row.get_by_role(
                    "button", name="Créer un mot de passe provisoire"
                ).click()
                page.locator("#message-confirm").click()
                temporary = page.locator("#message-text")
                temporary.wait_for()
                password = temporary.inner_text().strip()
                page.locator("#message-confirm").click()
                logout()

                page.goto(base + "/account")
                form = page.locator("#login")
                form.locator("[name=identifier]").fill("sacha")
                page.locator("#identify").click()
                page.locator("#use-current-password").click()
                form.locator("[name=password]").fill("erreur")
                form.get_by_role("button", name="Se connecter").click()
                page.get_by_text(
                    "Connexion refusée. Vérifie ton identifiant et ton mot de passe."
                ).wait_for()
                assert page.locator("#temporary-instructions").is_visible()
                form.locator("[name=password]").fill(password)
                form.locator("[name=new_password]").fill("mot-de-passe-final")
                form.get_by_role("button", name="Se connecter").click()
                page.locator("#connected").wait_for()
                assert page.request.get(api + "/me").json()["moderator"] is True
                created = page.request.post(
                    api + "/games",
                    headers={"X-Quiz-Request": "1"},
                    data={"title": "À supprimer"},
                )
                assert created.status == 201
                game_id = created.json()["id"]
                page.locator("#profile-panel summary").click()
                deletion = page.locator("#delete-account")
                deletion.locator("[name=password]").fill("mot-de-passe-incorrect")
                deletion.get_by_role("button").click()
                with page.expect_response(
                    lambda response: response.url.endswith("/api/preparation/profile")
                    and response.request.method == "DELETE"
                ) as denied:
                    page.locator("#message-confirm").click()
                assert denied.value.status == 401
                page.get_by_text(
                    "Connexion refusée. Vérifie ton identifiant et ton mot de passe."
                ).wait_for()
                assert page.locator("#connected").is_visible()
                deletion.locator("[name=password]").fill("mot-de-passe-final")
                deletion.get_by_role("button").click()
                page.locator("#message-cancel").click()
                assert page.locator("#connected").is_visible()
                deletion.get_by_role("button").click()
                page.locator("#message-confirm").click()
                page.locator("#anonymous").wait_for()
                with Session(engine) as db:
                    from quiz_engine.preparation.models import Game

                    assert db.get(Game, UUID(game_id)) is None
                assert not errors
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=10)
