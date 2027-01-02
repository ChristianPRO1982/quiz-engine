"""Translate plugin interface strings without translating saved values."""

import asyncio
from dataclasses import replace

from babel.messages.catalog import Catalog
from babel.messages.mofile import write_mo
from httpx import ASGITransport, AsyncClient
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401
from test_preparation_http import standalone_app  # noqa: F401
from test_preparation_service import ExamplePlugin

from quiz_engine.contracts.preparation import (
    ConfigurationDescription,
    ConfigurationField,
)
from quiz_engine.preparation.models import PluginCatalog
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import synchronize_catalog


def test_plugin_catalog_translates_interface_only(
    standalone_app,  # noqa: F811
    tmp_path,
    monkeypatch,
):
    app, engine = standalone_app
    package = tmp_path / "sample_plugin_i18n"
    package.mkdir()
    (package / "__init__.py").write_text("")
    locale = package / "locales" / "en" / "LC_MESSAGES"
    locale.mkdir(parents=True)
    catalog = Catalog(locale="en")
    for original, translated in [
        ("Example", "Translated plugin"),
        ("Title", "Translated label"),
        ("Invalid title", "Translated error"),
    ]:
        catalog.add(original, translated)
    with (locale / "messages.mo").open("wb") as output:
        write_mo(output, catalog)
    monkeypatch.syspath_prepend(str(tmp_path))
    plugin_type = type(
        "TranslatedPlugin", (ExamplePlugin,), {"__module__": "sample_plugin_i18n"}
    )
    plugin = plugin_type()
    original = plugin.get_declaration()
    plugin.get_declaration = lambda: replace(
        original,
        configuration=ConfigurationDescription(
            original.configuration.fields
            + (ConfigurationField("choice", "Choice", "select", choices=("Example",)),)
        ),
    )
    app.state.preparation_registry = PreparationRegistry([plugin])
    with Session(engine) as db, db.begin():
        synchronize_catalog(db, app.state.preparation_registry)
        db.get(PluginCatalog, "example").validated = True

    async def verify():
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="https://test",
            headers={"X-Quiz-Request": "1", "Accept-Language": "en-US"},
        ) as client:
            path = "/api/preparation"
            account = {
                "username": "translation",
                "first_name": "Test",
                "last_name": "User",
                "password": "password",
                "question_id": 1,
                "confirmed_question_id": 1,
                "answer": "test",
            }
            assert (
                await client.post(path + "/accounts", json=account)
            ).status_code == 201
            assert (
                await client.post(
                    path + "/login",
                    json={"identifier": "translation", "password": "password"},
                )
            ).status_code == 200
            plugins = (await client.get(path + "/plugins")).json()
            assert plugins[0]["name"] == "Translated plugin"
            game = (
                await client.post(path + "/games", json={"title": "Example"})
            ).json()
            game_path = path + "/games/" + game["id"]
            assert game["title"] == "Example"
            body = {
                "plugin_id": "example",
                "values": {"title": "Example", "choice": "Example"},
            }
            described = (
                await client.post(game_path + "/plugins/describe", json=body)
            ).json()
            assert described["fields"][0]["label"] == "Translated label"
            assert (
                described["fields"][1]["choice_labels"]["Example"]
                == "Translated plugin"
            )
            assert described["values"]["title"] == "Example"
            assert described["values"]["choice"] == "Example"
            assert (await client.post(game_path + "/lock")).status_code == 200
            saved = await client.post(
                game_path + "/stages",
                json={"plugin_id": "example", "values": {"title": "bad"}},
            )
            assert saved.status_code == 200, saved.text
            assert saved.json()["issues"][0]["message"] == "Translated error"
            reopened = (await client.get(game_path)).json()
            assert reopened["stages"][0]["issues"][0]["message"] == "Translated error"

    asyncio.run(verify())
    (locale / "messages.mo").write_bytes(b"corrupt")
    from quiz_engine.preparation.i18n import plugin_text

    assert (
        plugin_text(app.state.preparation_registry, "example", "en", "Title") == "Title"
    )


def test_english_catalog_covers_preparation_client_messages():
    from pathlib import Path

    from babel.messages.pofile import read_po

    from quiz_engine.preparation.messages import PREPARATION_MESSAGES

    path = Path("quiz_engine/i18n/locales/en/LC_MESSAGES/messages.po")
    with path.open(encoding="utf-8") as source:
        catalog = read_po(source)
    missing = [
        message
        for message in PREPARATION_MESSAGES
        if not (catalog.get(message) and catalog.get(message).string)
    ]
    assert missing == []
