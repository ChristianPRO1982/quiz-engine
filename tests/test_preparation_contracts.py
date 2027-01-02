import json
from dataclasses import replace

import pytest

from quiz_engine.contracts.preparation import (
    ConfigurationCorrectionRequest,
    ConfigurationCorrector,
    ConfigurationDescription,
    ConfigurationField,
    ConfigurationIssue,
    ConfigurationValidation,
    FieldCondition,
    PluginDeclaration,
    StageConfiguration,
    TimerConfiguration,
)
from quiz_engine.contracts.serialization import dump_model, load_model


def declaration() -> dict:
    return {
        "id": "group_form",
        "name": "Formulaire",
        "version": "2.0.0",
        "family": "contribution",
        "subfamilies": ["form", "collaboration"],
        "configuration": {
            "fields": [
                {
                    "id": "mode",
                    "label": "Mode",
                    "type": "select",
                    "choices": ["A", "B"],
                },
                {
                    "id": "enabled",
                    "label": "Enabled",
                    "type": "checkbox",
                    "default": False,
                },
            ],
        },
    }


def test_declaration_round_trip_preserves_field_and_choice_order():
    data = declaration()
    plugin = load_model(PluginDeclaration, data)
    assert json.loads(json.dumps(dump_model(plugin))) == data

    data = {key: value for key, value in data.items() if key != "subfamilies"}
    assert load_model(PluginDeclaration, data).subfamilies == ()


@pytest.mark.parametrize(
    ("key", "invalid"),
    [
        ("id", "__"),
        ("id", "Presentation"),
        ("name", "a" * 201),
        ("version", "v" * 13),
        ("family", "lecture"),
        ("family", "presentation"),
        ("subfamilies", ["form", "form"]),
        ("subfamilies", ["formulaire"]),
    ],
)
def test_declaration_rejects_bad_identity_or_catalog_membership(key, invalid):
    with pytest.raises(ValueError):
        PluginDeclaration.from_transport_dict({**declaration(), key: invalid})


def test_presentation_can_declare_a_timer_but_cannot_declare_contestation():
    timer = ConfigurationField("timer", "Timer", "canonical", option="timer")
    contest = ConfigurationField("contest", "Contest", "canonical", option="contest")
    plugin = PluginDeclaration(
        "slide", "Slide", "1.0.0", "presentation", ConfigurationDescription((timer,))
    )
    with pytest.raises(ValueError, match="does not allow participant contests"):
        replace(plugin, configuration=ConfigurationDescription((timer, contest)))


def test_field_conditions_reject_duplicates_invalid_dependencies_and_cycles():
    field = ConfigurationField("switch", "Switch", "checkbox")
    with pytest.raises(ValueError, match="unique regardless of case"):
        ConfigurationDescription((field, replace(field, id="SWITCH")))
    dependent = ConfigurationField(
        "details", "Details", "text", visible_if=FieldCondition("switch", "yes")
    )
    with pytest.raises(ValueError, match="invalid visibility"):
        ConfigurationDescription((field, dependent))
    first = replace(field, visible_if=FieldCondition("second", True))
    second = replace(field, id="second", visible_if=FieldCondition("switch", True))
    with pytest.raises(ValueError, match="cycle"):
        ConfigurationDescription((first, second))


def test_hidden_fields_reset_and_required_fields_are_checked_only_when_visible():
    schema = ConfigurationDescription(
        (
            ConfigurationField(
                "details",
                "Details",
                "text",
                required=True,
                default="Default",
                visible_if=FieldCondition("switch", True),
            ),
            ConfigurationField(
                "extra",
                "Extra",
                "markdown",
                required=True,
                visible_if=FieldCondition("switch", True),
            ),
            ConfigurationField("switch", "Switch", "checkbox", default=False),
        )
    )
    values, hidden = schema.effective_values(
        {"details": "Edited", "extra": "Old"}, use_defaults=True
    )
    assert hidden == {"details", "extra"}
    assert values == {"switch": False, "details": "Default"}
    assert schema.validate(values).errors == ()
    visible, hidden = schema.effective_values({**values, "switch": True})
    assert not hidden
    assert visible["details"] == "Default"
    assert [
        (issue.code, issue.field_id) for issue in schema.validate(visible).errors
    ] == [
        ("required", "extra"),
    ]
    assert schema.effective_values({"switch": 1})[1] == {"details", "extra"}


def test_predefined_choices_are_resolved_by_the_engine():
    schema = ConfigurationDescription(
        (
            ConfigurationField("mode", "Mode", "select", choice_source="modes"),
            ConfigurationField(
                "details", "Details", "text", visible_if=FieldCondition("mode", "long")
            ),
        )
    )
    with pytest.raises(ValueError, match="unknown choice_source"):
        schema.validate_choice_sources({})
    with pytest.raises(ValueError, match="invalid visibility"):
        schema.validate_choice_sources({"modes": ("short",)})
    choices = {"modes": ("short", "long")}
    assert schema.validate({"mode": "short"}, choices).errors == ()
    assert schema.validate({"mode": "other"}, choices).errors[0].code == "invalid_value"


def test_value_validation_keeps_zero_and_false_distinct_from_missing():
    schema = ConfigurationDescription(
        (
            ConfigurationField("count", "Count", "integer", required=True, min=-2),
            ConfigurationField("flag", "Flag", "checkbox", required=True),
            ConfigurationField("title", "Title", "text"),
        )
    )
    assert schema.validate({"count": 0, "flag": False, "title": "x" * 300}).errors == ()
    assert {
        issue.field_id
        for issue in schema.validate({"count": False, "title": "x" * 301}).errors
    } == {"count", "flag", "title"}


def test_timer_defaults_and_disabled_round_trip_retain_durations():
    active = TimerConfiguration.initial(
        "interactive_activity", is_exam=False, default_duration_seconds=45
    )
    assert active == TimerConfiguration(True, 45, 0)
    for family, is_exam in [("interactive_activity", True), ("presentation", False)]:
        assert not TimerConfiguration.initial(
            family, is_exam=is_exam, default_duration_seconds=45
        ).enabled
    edited = TimerConfiguration(True, 35, 7)
    disabled = replace(edited, enabled=False)
    restored = TimerConfiguration.from_transport_dict(dump_model(disabled))
    assert replace(restored, enabled=True) == edited
    with pytest.raises(ValueError, match="requires a duration"):
        TimerConfiguration(True)


def test_plugin_correction_is_a_candidate_and_errors_can_target_fields():
    class ExamplePlugin:
        def get_declaration(self):
            return PluginDeclaration.from_transport_dict(declaration())

        def describe_configuration(self, saved_configuration):
            return self.get_declaration().configuration

        def validate_configuration(self, configuration):
            if configuration.values.get("mode") == "A":
                return ConfigurationValidation(
                    (ConfigurationIssue("unsupported_mode", "Choose mode B.", "mode"),)
                )
            return ConfigurationValidation()

        def propose_configuration_correction(self, request):
            if request.previous_version == "1":
                mode = request.configuration.values.pop("legacyMode")
                return StageConfiguration({"mode": mode, "enabled": False})
            return None

    plugin: ConfigurationCorrector = ExamplePlugin()
    saved = StageConfiguration({"legacyMode": "B"})
    request = ConfigurationCorrectionRequest("1", saved)
    restored = load_model(ConfigurationCorrectionRequest, dump_model(request))
    assert restored == request
    candidate = plugin.propose_configuration_correction(request)
    assert candidate is not None
    description = plugin.describe_configuration(candidate)
    assert description.validate(candidate.values).errors == ()
    assert plugin.validate_configuration(candidate).errors == ()
    assert saved.values == {"legacyMode": "B"}
    error = plugin.validate_configuration(StageConfiguration({"mode": "A"}))
    assert dump_model(error) == {
        "errors": [
            {
                "code": "unsupported_mode",
                "message": "Choose mode B.",
                "field_id": "mode",
            }
        ]
    }
    assert load_model(ConfigurationValidation, dump_model(error)) == error


@pytest.mark.parametrize("version", ["1", "01.2.3", "1.2.3-rc", "1.2.123456789"])
def test_declaration_rejects_noncanonical_version(version):
    data = declaration()
    data["version"] = version
    with pytest.raises(ValueError, match="plugin version"):
        PluginDeclaration.from_transport_dict(data)


@pytest.mark.parametrize(
    ("allows_changes", "advances_when_all_answered", "expected"),
    [(False, False, 0), (False, True, 0), (True, False, 0), (True, True, 5)],
)
def test_timer_buffer_default_follows_plugin_capabilities(
    allows_changes, advances_when_all_answered, expected
):
    timer = TimerConfiguration.initial(
        "interactive_activity",
        is_exam=False,
        default_duration_seconds=30,
        allows_answer_changes=allows_changes,
        advances_when_all_answered=advances_when_all_answered,
    )
    assert timer.buffer_seconds == expected
    assert (
        TimerConfiguration.from_transport_dict(
            {"enabled": True, "duration_seconds": 30, "buffer_seconds": 2}
        ).buffer_seconds
        == 2
    )


def test_each_timer_declares_its_own_capabilities():
    fields = [
        {"id": "intro", "label": "Intro", "type": "canonical", "option": "timer"},
        {
            "id": "answer",
            "label": "Réponse",
            "type": "canonical",
            "option": "timer",
            "allows_answer_changes": True,
            "advances_when_all_answered": True,
        },
    ]
    data = {**declaration(), "configuration": {"fields": fields}}
    plugin = PluginDeclaration.from_transport_dict(data)
    assert dump_model(plugin) == data
    intro, answer = plugin.configuration.fields
    assert intro.allows_answer_changes is None
    assert answer.allows_answer_changes is True
    assert answer.advances_when_all_answered is True


@pytest.mark.parametrize("value", [1, "true", [], {}])
def test_timer_capabilities_require_booleans(value):
    with pytest.raises(ValueError, match="timer capability"):
        ConfigurationField(
            "timer",
            "Timer",
            "canonical",
            option="timer",
            allows_answer_changes=value,
        )


def test_timer_capabilities_are_rejected_for_other_fields():
    with pytest.raises(ValueError, match="timer capability"):
        ConfigurationField("other", "Other", "checkbox", allows_answer_changes=False)


@pytest.mark.parametrize(
    "family",
    [
        "presentation",
        "interactive_activity",
        "contribution",
        "restitution",
    ],
)
@pytest.mark.parametrize("is_exam", [False, True])
def test_timer_enabled_default_by_family_and_exam(family, is_exam):
    timer = TimerConfiguration.initial(
        family,
        is_exam=is_exam,
        default_duration_seconds=37,
        allows_answer_changes=True,
        advances_when_all_answered=True,
    )
    assert timer.enabled is (family == "interactive_activity" and not is_exam)
    assert timer.duration_seconds == 37
    assert timer.buffer_seconds == 5
