"""Catalog synchronization through the application lifespan."""

import asyncio
from argparse import Namespace
from importlib import import_module
from types import SimpleNamespace
from uuid import uuid4

import pytest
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
from quiz_engine.preparation.service import synchronize_catalog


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
                    assert plugin.version == "1.0.0"
                    installed = session.get(PluginInstallation, "example")
                    assert installed.version == "1.0.0"

        asyncio.run(run_lifespan())

        # A failed rebuild must restore both the installed set and moderation.
        with Session(engine) as session, session.begin():
            session.get(PluginCatalog, "example").validated = True
        broken = SimpleNamespace(
            declarations={
                "broken": SimpleNamespace(id="broken", version="1", family=None)
            }
        )
        with pytest.raises(sa.exc.IntegrityError):
            with Session(engine) as session, session.begin():
                synchronize_catalog(session, broken)
        with Session(engine) as session:
            assert session.get(PluginInstallation, "example").version == "1.0.0"
            reference = session.get(PluginCatalog, "example")
            assert reference.available is True
            assert reference.validated is True

        # Removing the plugin clears the technical registry, not its reference.
        with Session(engine) as session, session.begin():
            synchronize_catalog(session, PreparationRegistry([]))
        with Session(engine) as session:
            assert session.get(PluginInstallation, "example") is None
            reference = session.get(PluginCatalog, "example")
            assert reference.available is False
            assert reference.validated is True
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )


def test_container_refuses_workers_after_registry_transaction_failure(
    postgres,  # noqa: F811
    tmp_path,
):
    import os
    import socket
    import subprocess
    import sys
    import time
    from pathlib import Path

    from sqlalchemy.engine import make_url

    url, admin = postgres
    schema = f"prep_{uuid4().hex}"
    settings = DatabaseSettings(schema)
    engine = preparation_engine(url, settings)
    config_path = tmp_path / "config.ini"
    config_path.write_text(
        f"[preparation_database]\nschema={schema}\nusers=local\ngroups=local\n"
    )
    config = Config("alembic.ini")
    config.cmd_opts = Namespace(x=[f"config={config_path}"])
    config.attributes["database_url"] = url
    db_url = make_url(url)
    secret = tmp_path / "secret"
    secret.write_text(db_url.password or "", encoding="utf-8")
    (tmp_path / "sample_plugin.py").write_text(
        """
import os
from pathlib import Path
from quiz_engine.contracts.preparation import (
    PluginDeclaration, ConfigurationDescription,
)

class Plugin:
    def get_declaration(self):
        with Path(os.environ["IDENTIFICATION_LOG"]).open("a") as log:
            log.write("identified\\n")
        return PluginDeclaration("sample", "Sample", "1.0.0", "presentation",
                                 ConfigurationDescription(()))
    def describe_configuration(self, config):
        return ConfigurationDescription(())
    def validate_configuration(self, config):
        raise NotImplementedError
""",
        encoding="utf-8",
    )
    metadata = tmp_path / "sample_plugin-1.0.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: sample-plugin\nVersion: 1.0\n"
    )
    (metadata / "entry_points.txt").write_text(
        "[quiz_engine.preparation_plugins]\nsample = sample_plugin:Plugin\n"
    )
    root = Path(__file__).resolve().parents[1]
    environment = os.environ.copy()
    environment.pop("QUIZ_ENGINE_STARTUP_MANIFEST", None)
    environment.update(
        {
            "PYTHONPATH": os.pathsep.join([str(tmp_path), str(root)]),
            "DB_USER": db_url.username or "",
            "DB_NAME": db_url.database or "",
            "DB_HOST": db_url.host or "",
            "DB_PORT": str(db_url.port or 5432),
            "DB_PASSWORD_FILE": str(secret),
            "WEB_CONCURRENCY": "2",
            "IDENTIFICATION_LOG": str(tmp_path / "identified"),
            "PATH": os.pathsep.join(
                [str(Path(sys.executable).parent), os.environ["PATH"]]
            ),
        }
    )
    try:
        with admin.begin() as connection:
            connection.execute(sa.schema.CreateSchema(schema))
        command.upgrade(config, "head")
        with engine.begin() as connection:
            connection.exec_driver_sql(
                f"INSERT INTO {schema}.plugin_catalog "
                "(plugin_id, version, family, available, validated) "
                "VALUES ('old', '1.0.0', 'presentation', true, true)"
            )
            connection.exec_driver_sql(
                f"INSERT INTO {schema}.plugin_installation "
                "(plugin_id, version, family) "
                "VALUES ('old', '1.0.0', 'presentation')"
            )
            connection.exec_driver_sql(
                f"CREATE FUNCTION {schema}.reject_plugin() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN "
                "RAISE EXCEPTION 'intentional registry failure'; END; $$"
            )
            connection.exec_driver_sql(
                f"CREATE TRIGGER reject_plugin BEFORE INSERT ON "
                f"{schema}.plugin_installation "
                f"FOR EACH ROW EXECUTE FUNCTION {schema}.reject_plugin()"
            )
        result = subprocess.run(
            [sys.executable, "-m", "quiz_engine.startup"],
            cwd=tmp_path,
            env=environment,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        assert result.returncode != 0
        assert "intentional registry failure" in result.stderr
        assert "Application startup complete" not in result.stderr
        assert "Started server process" not in result.stderr
        with Session(engine) as session:
            reference = session.get(PluginCatalog, "old")
            assert reference.available is True and reference.validated is True
            assert session.get(PluginInstallation, "old").version == "1.0.0"
            assert session.get(PluginCatalog, "sample") is None

        # A successful restart must finish the transaction before both workers run.
        with engine.begin() as connection:
            connection.exec_driver_sql(
                f"DROP TRIGGER reject_plugin ON {schema}.plugin_installation"
            )
        (tmp_path / "identified").unlink()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        environment["UVICORN_PORT"] = str(port)
        log_path = tmp_path / "startup.log"
        with log_path.open("w+", encoding="utf-8") as log:
            process = subprocess.Popen(
                [sys.executable, "-m", "quiz_engine.startup"],
                cwd=tmp_path,
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            try:
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    output = log_path.read_text(encoding="utf-8")
                    if output.count("Application startup complete.") >= 2:
                        break
                    if process.poll() is not None:
                        pytest.fail(output)
                    time.sleep(0.1)
                else:
                    pytest.fail(log_path.read_text(encoding="utf-8"))
                assert (tmp_path / "identified").read_text().splitlines() == [
                    "identified"
                ]
                with Session(engine) as session:
                    assert session.get(PluginInstallation, "sample").version == "1.0.0"
                    assert session.get(PluginInstallation, "old") is None
                    assert session.get(PluginCatalog, "old").validated is True
                    assert session.get(PluginCatalog, "old").available is False
            finally:
                process.terminate()
                process.wait(timeout=10)
    finally:
        engine.dispose()
        with admin.begin() as connection:
            connection.execute(
                sa.schema.DropSchema(schema, cascade=True, if_exists=True)
            )
