"""Container startup must finish the campaign before workers launch."""

import json
from contextlib import asynccontextmanager

import pytest

from quiz_engine import startup
from quiz_engine.preparation.registry import PreparationRegistry


def test_preparation_does_not_return_manifest_if_startup_fails():
    import asyncio
    from types import SimpleNamespace

    @asynccontextmanager
    async def failing_lifespan(app):
        raise RuntimeError("registry transaction failed")
        yield

    app = SimpleNamespace(
        router=SimpleNamespace(lifespan_context=failing_lifespan),
        state=SimpleNamespace(preparation_registry=PreparationRegistry([])),
    )
    with pytest.raises(RuntimeError, match="transaction failed"):
        asyncio.run(startup.prepare(app))


def test_worker_uses_manifest_without_running_discovery(tmp_path, monkeypatch):
    from quiz_engine.app import create_app

    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({"declarations": {}, "entry_names": {}}))
    monkeypatch.setenv("QUIZ_ENGINE_STARTUP_MANIFEST", str(path))

    def fail_discovery(**kwargs):
        raise AssertionError("worker must not run identification")

    monkeypatch.setattr(PreparationRegistry, "discover", fail_discovery)
    app = create_app()
    assert app.state.preparation_registry.declarations == {}


def test_multiple_workers_restore_the_same_validated_manifest(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    from test_preparation_service import ExamplePlugin

    calls = []

    class TestPlugin(ExamplePlugin):
        def get_declaration(self):
            calls.append("identify")
            return super().get_declaration()

    class Entry:
        name = "test"

        def load(self):
            return TestPlugin

    entry = Entry()
    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: [entry]
    )
    registry = PreparationRegistry.discover()
    manifest = registry.worker_manifest()
    manifest_file = tmp_path / "manifest.json"
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    def start_worker():
        worker_manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        return PreparationRegistry.load_worker_manifest(worker_manifest)

    with ThreadPoolExecutor(max_workers=2) as pool:
        workers = list(pool.map(lambda _: start_worker(), range(2)))
    assert all(worker.snapshot() == manifest["declarations"] for worker in workers)
    assert calls == ["identify"]


@pytest.mark.skipif(
    not __import__("os").getenv("QUIZ_MULTIWORKER_TEST"),
    reason="Requires local process and socket access.",
)
def test_uvicorn_workers_share_one_identification(tmp_path, monkeypatch):
    import os
    import socket
    import subprocess
    import sys
    import time
    from pathlib import Path

    import httpx

    root = Path(__file__).resolve().parents[1]
    marker = tmp_path / "identified.txt"
    (tmp_path / "dummy_plugin.py").write_text(
        """
import os
from pathlib import Path
from quiz_engine.contracts.preparation import (
    PluginDeclaration, ConfigurationDescription,
)

class Plugin:
    def get_declaration(self):
        with Path(os.environ["DUMMY_MARKER"]).open("a") as file:
            file.write("identified\\n")
        return PluginDeclaration(
            "dummy", "Dummy", "1.0.0", "presentation", ConfigurationDescription(())
        )
    def describe_configuration(self, config):
        return ConfigurationDescription(())
    def validate_configuration(self, config):
        raise NotImplementedError
""",
        encoding="utf-8",
    )
    metadata = tmp_path / "dummy_plugin-1.0.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text(
        "Metadata-Version: 2.1\nName: dummy-plugin\nVersion: 1.0\n"
    )
    (metadata / "entry_points.txt").write_text(
        "[quiz_engine.preparation_plugins]\ndummy = dummy_plugin:Plugin\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setenv("DUMMY_MARKER", str(marker))
    registry = PreparationRegistry.discover()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(registry.worker_manifest()))

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    environment = os.environ.copy()
    environment["PYTHONPATH"] = os.pathsep.join([str(tmp_path), str(root)])
    environment["QUIZ_ENGINE_STARTUP_MANIFEST"] = str(manifest)
    environment.pop("DB_PASSWORD_FILE", None)
    environment.pop("DB_PASSWORD_FILE_HOST", None)
    log = tmp_path / "uvicorn.log"
    with log.open("w+") as output:
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "quiz_engine.app:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--workers",
                "2",
                "--log-level",
                "info",
            ],
            cwd=root,
            env=environment,
            stdout=output,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                output.flush()
                if log.read_text().count("Application startup complete.") >= 2:
                    break
                if process.poll() is not None:
                    pytest.fail(log.read_text())
                time.sleep(0.1)
            else:
                pytest.fail(log.read_text())
            assert httpx.get(f"http://127.0.0.1:{port}/health").json() == {
                "status": "ok"
            }
            assert marker.read_text().splitlines() == ["identified"]
        finally:
            process.terminate()
            process.wait(timeout=10)
