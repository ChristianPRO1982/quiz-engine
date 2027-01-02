"""Check configuration upgrades preserve saved values on failure."""

from uuid import uuid4

from quiz_engine.contracts.preparation import (
    ConfigurationDescription,
    ConfigurationField,
    ConfigurationIssue,
    ConfigurationValidation,
    PluginDeclaration,
    StageConfiguration,
)
from quiz_engine.preparation.models import Game, GameStage, PluginCatalog
from quiz_engine.preparation.registry import PreparationRegistry
from quiz_engine.preparation.service import save_stage


class UpdatedPlugin:
    def __init__(self, corrected):
        self.corrected = corrected

    def get_declaration(self):
        return PluginDeclaration(
            id="sample",
            name="Sample",
            version="2.0.0",
            family="presentation",
            configuration=ConfigurationDescription(
                (ConfigurationField(id="text", label="Text", type="text"),)
            ),
        )

    def describe_configuration(self, saved_configuration):
        return self.get_declaration().configuration

    def validate_configuration(self, configuration):
        if configuration.values.get("text") == "corrected":
            return ConfigurationValidation()
        return ConfigurationValidation((ConfigurationIssue("invalid", "Invalid"),))

    def propose_configuration_correction(self, request):
        assert request.previous_version == "1"
        return StageConfiguration({"text": self.corrected})


class SessionStub:
    def __init__(self):
        self.catalog = PluginCatalog(
            plugin_id="sample", version="2.0.0", family="presentation", available=True
        )

    def get(self, model, key):
        return self.catalog

    def flush(self):
        pass


def test_correction_accepted_only_after_validation():
    stage = GameStage(
        id=uuid4(),
        plugin_id="sample",
        position=0,
        configuration={"values": {"old": "original"}},
        configuration_plugin_version="1",
        verification_state="pending",
    )
    game = Game(stages=[stage])
    session = SessionStub()
    registry = PreparationRegistry([UpdatedPlugin("invalid")])
    save_stage(session, game, registry, "sample", {"old": "original"}, stage.id)
    assert stage.configuration == {"values": {"old": "original"}}
    assert stage.configuration_plugin_version == "1"
    assert stage.verification_state == "invalid"

    stage.verification_state = "pending"
    registry = PreparationRegistry([UpdatedPlugin("corrected")])
    save_stage(session, game, registry, "sample", {"old": "original"}, stage.id)
    assert stage.configuration == {"values": {"text": "corrected"}}
    assert stage.configuration_plugin_version == "2.0.0"
    assert stage.verification_state == "valid"
