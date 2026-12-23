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


def test_final_restitution_must_be_last():
    from dataclasses import replace

    from test_preparation_service import ExamplePlugin

    from quiz_engine.contracts.preparation import ConfigurationDescription
    from quiz_engine.preparation.registry import PreparationRegistry

    plugin = ExamplePlugin()
    declaration = replace(
        plugin.get_declaration(),
        family="restitution",
        configuration=ConfigurationDescription.from_transport_dict(
            {
                "fields": [
                    {
                        "id": "final",
                        "label": "Final",
                        "type": "canonical",
                        "option": "final_results",
                    }
                ]
            }
        ),
    )
    plugin.get_declaration = lambda: declaration
    registry = PreparationRegistry([plugin])
    catalog = {
        "example": PluginCatalog(
            plugin_id="example",
            family="restitution",
            available=True,
            validated=True,
            version="1",
        )
    }

    def stage(position, final):
        return GameStage(
            plugin_id="example",
            position=position,
            configuration={"values": {"final": final}},
            verification_state="valid",
            verified_plugin_version="1",
        )

    game = Game(stages=[stage(0, True), stage(1, False)])
    assert game_readiness(game, catalog, registry) == "needs_attention"
    game.stages[0].position, game.stages[1].position = 1, 0
    assert game_readiness(game, catalog, registry) == "valid"
