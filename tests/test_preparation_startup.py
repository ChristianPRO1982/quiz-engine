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
