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
    monkeypatch.setenv("AUTH_MODE", "dev")
    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: [Entry()]
    )
    with pytest.raises(ValueError, match="invalid declaration"):
        create_app()


def test_application_exposes_discovered_preparation_plugins(monkeypatch):
    monkeypatch.setenv("AUTH_MODE", "dev")
    monkeypatch.setattr(
        "quiz_engine.preparation.registry.entry_points", lambda **kwargs: []
    )
    app = create_app()
    assert isinstance(app.state.preparation_registry, PreparationRegistry)
    assert app.state.preparation_registry.plugins == {}
