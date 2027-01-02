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
    from quiz_engine.preparation.service import game_plugin_compatibility_allows_launch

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
    assert not game_plugin_compatibility_allows_launch(game, catalog, registry)
    game.stages[0].position, game.stages[1].position = 1, 0
    assert game_readiness(game, catalog, registry) == "valid"
    assert game_plugin_compatibility_allows_launch(game, catalog, registry)


def test_pending_compatible_update_remains_eligible():
    from quiz_engine.preparation.service import stage_compatibility_allows_launch

    plugin = PluginCatalog(
        plugin_id="example",
        version="1.0.1",
        family="presentation",
        available=True,
        validated=True,
    )
    stage = GameStage(
        plugin_id="example",
        verification_state="pending",
        verified_plugin_version="1.0.0",
        compatibility_blocking=False,
    )
    assert (
        game_readiness(Game(stages=[stage]), {"example": plugin}) == "needs_attention"
    )
    assert stage_compatibility_allows_launch(stage, plugin)
    plugin.version = "2.0.0"
    assert not stage_compatibility_allows_launch(stage, plugin)
    plugin.version = "1.0.1"
    stage.compatibility_blocking = True
    assert not stage_compatibility_allows_launch(stage, plugin)
    stage.compatibility_blocking = False
    stage.verified_plugin_version = None
    assert not stage_compatibility_allows_launch(stage, plugin)
    stage.verified_plugin_version = "1.0.0"
    stage.verification_state = "invalid"
    assert not stage_compatibility_allows_launch(stage, plugin)
    stage.verification_state = "pending"
    plugin.validated = False
    assert not stage_compatibility_allows_launch(stage, plugin)
    assert not stage_compatibility_allows_launch(stage, None)


def test_game_plugin_eligibility_checks_every_stage_and_final_order():
    from test_preparation_service import ExamplePlugin

    from quiz_engine.preparation.registry import PreparationRegistry
    from quiz_engine.preparation.service import game_plugin_compatibility_allows_launch

    registry = PreparationRegistry([ExamplePlugin()])
    plugin = PluginCatalog(
        plugin_id="example",
        version="1.0.1",
        family="presentation",
        available=True,
        validated=True,
    )
    stage = GameStage(
        plugin_id="example",
        position=0,
        configuration={"values": {}},
        verification_state="pending",
        verified_plugin_version="1.0.0",
        compatibility_blocking=False,
    )
    game = Game(stages=[stage])
    assert game_plugin_compatibility_allows_launch(game, {"example": plugin}, registry)
    stage.compatibility_blocking = True
    assert not game_plugin_compatibility_allows_launch(
        game, {"example": plugin}, registry
    )
