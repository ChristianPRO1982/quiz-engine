"""Catalog synchronization through the application lifespan."""

import asyncio
from argparse import Namespace
from importlib import import_module
from uuid import uuid4

import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811
from test_preparation_service import ExamplePlugin

from alembic import command
from quiz_engine.app import create_app
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import PluginCatalog, PluginInstallation
from quiz_engine.preparation.registry import PreparationRegistry


def test_catalog_is_synchronized_on_startup(postgres, tmp_path, monkeypatch):  # noqa: F811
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
    monkeypatch.setenv("DB_PASSWORD_FILE", "unused")
    app_module = import_module("quiz_engine.app")
    monkeypatch.setattr(app_module.DatabaseSettings, "load", lambda *args: settings)
    monkeypatch.setattr(app_module, "database_url_from_environment", lambda: url)
    monkeypatch.setattr(
        app_module.PreparationRegistry,
        "discover",
        lambda **kwargs: PreparationRegistry([ExamplePlugin()]),
    )
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        app = create_app()

        async def run_lifespan():
            async with app.router.lifespan_context(app):
                with Session(engine) as session:
                    plugin = session.get(PluginCatalog, "example")
                    assert plugin.available is True
                    assert plugin.validated is False
                    assert plugin.version == "1"
                    installed = session.get(PluginInstallation, "example")
                    assert installed.version == "1"

        asyncio.run(run_lifespan())
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
