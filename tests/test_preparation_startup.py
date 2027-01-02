"""Preparation plugin discovery at application startup."""

import pytest

from quiz_engine.app import create_app
from quiz_engine.preparation.registry import PreparationRegistry


class BrokenPlugin:
    def get_declaration(self):
        return {"id": "invalid"}


class Entry:
    name = "broken"

    def load(self):
        return BrokenPlugin


def test_invalid_preparation_plugin_blocks_application(monkeypatch):
    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: [Entry()]
    )
    with pytest.raises(ValueError, match="invalid declaration"):
        create_app()


def test_application_exposes_discovered_preparation_plugins(monkeypatch):
    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: []
    )
    app = create_app()
    assert isinstance(app.state.preparation_registry, PreparationRegistry)
    assert app.state.preparation_registry.plugins == {}


def test_stalled_plugin_does_not_queue_another_exchange():
    from threading import Event

    registry = PreparationRegistry([])
    registry.timeout_seconds = 0.02
    release = Event()
    called = Event()

    def stall() -> None:
        release.wait(timeout=2)

    try:
        with pytest.raises(TimeoutError):
            registry.call("example", stall)
        with pytest.raises(TimeoutError):
            registry.call("example", called.set)
        assert not called.is_set()
        assert registry.call("other", lambda: "available") == "available"
    finally:
        release.set()


def test_identification_timeout_blocks_registry():
    from threading import Event

    release = Event()

    class StalledPlugin:
        def get_declaration(self):
            release.wait(timeout=2)

    try:
        with pytest.raises(ValueError, match="identification exceeded deadline"):
            PreparationRegistry([StalledPlugin()], timeout_seconds=0.02)
    finally:
        release.set()


def test_discovery_reports_independent_failures(monkeypatch, caplog):
    from test_preparation_service import ExamplePlugin

    class LoadFailure:
        name = "broken_loader"

        def load(self):
            raise RuntimeError("load error")

    class GoodEntry:
        name = "good"

        def load(self):
            return ExamplePlugin

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points",
        lambda **kwargs: [LoadFailure(), Entry(), GoodEntry()],
    )
    with pytest.raises(ValueError, match="broken_loader.*invalid declaration"):
        PreparationRegistry.discover()
    assert "load failed" in caplog.text
    assert "invalid declaration" in caplog.text


def test_identification_rejects_missing_required_methods():
    from test_preparation_service import ExamplePlugin

    class Incomplete:
        def get_declaration(self):
            return ExamplePlugin().get_declaration()

    with pytest.raises(ValueError, match="missing required methods"):
        PreparationRegistry([Incomplete()])


def test_stalled_loading_does_not_prevent_other_checks(monkeypatch, caplog):
    from threading import Event

    from test_preparation_service import ExamplePlugin

    release = Event()
    checked = Event()

    class StalledEntry:
        name = "stalled"

        def load(self):
            release.wait(timeout=2)

    class CheckedEntry:
        name = "checked"

        def load(self):
            checked.set()
            return ExamplePlugin

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points",
        lambda **kwargs: [StalledEntry(), CheckedEntry()],
    )
    try:
        with pytest.raises(ValueError, match="stalled: load failed"):
            PreparationRegistry.discover(timeout_seconds=0.02)
        assert checked.is_set()
        assert "loading exceeded deadline" in caplog.text
    finally:
        release.set()


def test_protocol_checks_continue_when_identification_fails(caplog):
    class BrokenAndIncomplete:
        def get_declaration(self):
            raise ValueError("declaration failure")

    with pytest.raises(ValueError) as error:
        PreparationRegistry([BrokenAndIncomplete()])

    assert "missing required methods" in str(error.value)
    assert "declaration failure" in str(error.value)
    assert "declaration-dependent checks blocked" in caplog.text


def test_worker_restores_validated_declarations_without_reidentifying():
    from test_preparation_service import ExamplePlugin

    plugin = ExamplePlugin()
    registry = PreparationRegistry([plugin])
    snapshot = registry.snapshot()

    class WorkerPlugin(ExamplePlugin):
        def get_declaration(self):
            raise AssertionError("Identification must not run again.")

    worker = PreparationRegistry.from_snapshot(snapshot, {"example": WorkerPlugin()})
    assert worker.declarations["example"] == registry.declarations["example"]
    with pytest.raises(ValueError, match="differs"):
        PreparationRegistry.from_snapshot(snapshot, {})


def test_worker_manifest_loads_instances_without_identifying(monkeypatch):
    from test_preparation_service import ExamplePlugin

    calls = []

    class Plugin(ExamplePlugin):
        def get_declaration(self):
            calls.append("identified")
            return super().get_declaration()

    class TestEntry:
        name = "test_entry"

        def load(self):
            return Plugin

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: [TestEntry()]
    )
    registry = PreparationRegistry.discover()
    manifest = registry.worker_manifest()
    assert manifest["entry_names"] == {"example": "test_entry"}
    worker = PreparationRegistry.load_worker_manifest(manifest)
    assert list(worker.plugins) == ["example"]
    assert calls == ["identified"]

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: []
    )
    with pytest.raises(ValueError, match="differs"):
        PreparationRegistry.load_worker_manifest(manifest)


def test_report_identifies_entry_point_and_successful_plugins(monkeypatch, caplog):
    import logging

    from test_preparation_service import ExamplePlugin

    class GoodEntry:
        name = "installed_good"

        def load(self):
            return ExamplePlugin

    class BadEntry:
        name = "installed_bad"

        def load(self):
            return BrokenPlugin

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points",
        lambda **kwargs: [BadEntry(), GoodEntry()],
    )
    caplog.set_level(logging.INFO, logger="quiz_engine.preparation.registry")
    with pytest.raises(ValueError):
        PreparationRegistry.discover()
    assert "installed_bad" in caplog.text
    assert "declaration-dependent checks blocked" in caplog.text
    assert "example (entry point installed_good): checks passed" in caplog.text
    assert "Plugin startup failed" in caplog.text


def test_campaign_reports_multiple_failures_and_checks_remaining_plugins(
    monkeypatch, caplog
):
    import logging
    from threading import Event

    from test_preparation_service import ExamplePlugin

    release = Event()
    good_checked = Event()

    class LoadFailure:
        name = "bad_load"

        def load(self):
            raise OSError("missing module")

    class SlowPlugin(ExamplePlugin):
        def get_declaration(self):
            release.wait(timeout=2)

    class SlowEntry:
        name = "slow"

        def load(self):
            return SlowPlugin

    class GoodPlugin(ExamplePlugin):
        def get_declaration(self):
            good_checked.set()
            return super().get_declaration()

    class GoodEntry:
        name = "valid"

        def load(self):
            return GoodPlugin

    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points",
        lambda **kwargs: [LoadFailure(), SlowEntry(), GoodEntry()],
    )
    caplog.set_level(logging.INFO, logger="quiz_engine.preparation.registry")
    try:
        with pytest.raises(ValueError) as error:
            PreparationRegistry.discover(timeout_seconds=0.05)
        report = str(error.value)
        assert "bad_load: load failed: missing module" in report
        assert "slow: identification exceeded deadline" in report
        assert good_checked.is_set()
        assert "example (entry point valid): checks passed" in caplog.text
        assert "identification and protocol checks blocked" in caplog.text
        assert "declaration-dependent checks blocked" in caplog.text
        assert "Plugin startup failed" in caplog.text
    finally:
        release.set()


def test_duplicate_plugin_identifiers_refuse_startup():
    from test_preparation_service import ExamplePlugin

    with pytest.raises(ValueError, match="duplicate plugin identifier"):
        PreparationRegistry([ExamplePlugin(), ExamplePlugin()])


def test_declaration_must_have_a_valid_json_representation():
    from test_preparation_service import ExamplePlugin

    class BrokenTransport(ExamplePlugin):
        def get_declaration(self):
            declaration = super().get_declaration()
            object.__setattr__(declaration, "short_description", object())
            return declaration

    with pytest.raises(ValueError, match="JSON-like"):
        PreparationRegistry([BrokenTransport()])
