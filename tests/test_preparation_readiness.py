"""Game status gives unavailable plugins priority over configuration errors."""

from quiz_engine.preparation.models import Game, GameStage, PluginCatalog
from quiz_engine.preparation.service import game_readiness


def test_status_tracks_plugin_availability_and_verified_version():
    stage = GameStage(
        plugin_id="example",
        verification_state="valid",
        verified_plugin_version="1",
    )
    game = Game(stages=[stage])
    plugin = PluginCatalog(
        plugin_id="example",
        version="1",
        family="presentation",
        available=True,
        validated=True,
    )
    assert game_readiness(game, {"example": plugin}) == "valid"
    plugin.version = "2"
    assert game_readiness(game, {"example": plugin}) == "needs_attention"
    plugin.validated = False
    assert game_readiness(game, {"example": plugin}) == "unavailable"
    assert game_readiness(game, {}) == "unavailable"
