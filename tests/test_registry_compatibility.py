"""Exercise registry reconstruction and game compatibility on PostgreSQL."""

from argparse import Namespace
from dataclasses import replace
from uuid import uuid4

import pytest
import sqlalchemy as sa
from alembic.config import Config
from sqlalchemy.orm import Session
from test_preparation_database import postgres  # noqa: F401, F811
from test_preparation_service import ExamplePlugin

from alembic import command
from quiz_engine.preparation.database import DatabaseSettings, preparation_engine
from quiz_engine.preparation.models import (
    Account,
    Game,
    PluginCatalog,
    PluginInstallation,
)
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import (
    create_game,
    game_plugin_compatibility_allows_launch,
    game_readiness,
    save_stage,
    synchronize_catalog,
)


def registry_for(version):
    plugin = ExamplePlugin()
    declaration = replace(plugin.get_declaration(), version=version)
    plugin.get_declaration = lambda: declaration
    return PreparationRegistry([plugin])


def test_reconstruction_versions_and_rollback(postgres, tmp_path):  # noqa: F811
    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    engine = preparation_engine(url, DatabaseSettings(schema))
    config_path = tmp_path / "config.ini"
    config_path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={config_path}"])
    config.attributes["database_url"] = url
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        initial = registry_for("1.0.0")
        with Session(engine) as db, db.begin():
            synchronize_catalog(db, initial)
            db.get(PluginCatalog, "example").validated = True
            owner = Account()
            db.add(owner)
            db.flush()
            game = create_game(db, owner.id, "Test")
            save_stage(db, game, initial, "example", {"title": "Saved"})
            game_id = game.id

        def rebuild(version):
            registry = registry_for(version)
            with Session(engine) as db, db.begin():
                synchronize_catalog(db, registry)
            return registry

        def check(registry, state, eligible, blocking, version):
            with Session(engine) as db:
                game = db.get(Game, game_id)
                reference = db.get(PluginCatalog, "example")
                catalog = {"example": reference}
                assert reference.validated
                assert game_readiness(game, catalog, registry) == state
                assert (
                    game_plugin_compatibility_allows_launch(game, catalog, registry)
                    is eligible
                )
                assert game.stages[0].compatibility_blocking is blocking
                assert game.stages[0].configuration == {"values": {"title": "Saved"}}
                assert db.get(PluginInstallation, "example").version == version

        check(rebuild("1.0.0"), "valid", True, False, "1.0.0")
        check(rebuild("1.0.1"), "needs_attention", True, False, "1.0.1")
        check(rebuild("1.1.0"), "needs_attention", True, False, "1.1.0")
        check(rebuild("2.0.0"), "needs_attention", False, True, "2.0.0")
        check(rebuild("2.0.1"), "needs_attention", False, True, "2.0.1")
        with Session(engine) as db, db.begin():
            game = db.get(Game, game_id)
            save_stage(
                db,
                game,
                registry_for("2.0.1"),
                "example",
                {"title": "Saved"},
                game.stages[0].id,
            )
        check(registry_for("2.0.1"), "valid", True, False, "2.0.1")
        check(rebuild("1.9.0"), "needs_attention", False, True, "1.9.0")

        with Session(engine) as db, db.begin():
            game = db.get(Game, game_id)
            save_stage(
                db,
                game,
                registry_for("1.9.0"),
                "example",
                {"title": "Saved"},
                game.stages[0].id,
            )
            db.get(PluginCatalog, "example").version = "ancienne"
        check(rebuild("1.9.1"), "needs_attention", False, True, "1.9.1")

        # A failure after version processing must roll back every affected table.
        with Session(engine) as db, db.begin():
            game = db.get(Game, game_id)
            save_stage(
                db,
                game,
                registry_for("1.9.1"),
                "example",
                {"title": "Saved"},
                game.stages[0].id,
            )
        with engine.begin() as connection:
            connection.exec_driver_sql(
                f"CREATE FUNCTION {schema}.reject_plugin() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'failure'; END; $$"
            )
            connection.exec_driver_sql(
                "CREATE TRIGGER reject_plugin BEFORE INSERT ON "
                f"{schema}.plugin_installation "
                f"FOR EACH ROW EXECUTE FUNCTION {schema}.reject_plugin()"
            )
        with pytest.raises(sa.exc.DBAPIError):
            rebuild("2.0.0")
        check(registry_for("1.9.1"), "valid", True, False, "1.9.1")
        with engine.begin() as connection:
            connection.exec_driver_sql(
                f"DROP TRIGGER reject_plugin ON {schema}.plugin_installation"
            )
        with Session(engine) as db, db.begin():
            synchronize_catalog(db, PreparationRegistry([]))
        with Session(engine) as db:
            reference = db.get(PluginCatalog, "example")
            game = db.get(Game, game_id)
            assert reference.validated and not reference.available
            assert db.get(PluginInstallation, "example") is None
            assert game_readiness(game, {"example": reference}) == "unavailable"
            assert game.stages[0].configuration == {"values": {"title": "Saved"}}
        check(rebuild("1.9.1"), "valid", True, False, "1.9.1")
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
