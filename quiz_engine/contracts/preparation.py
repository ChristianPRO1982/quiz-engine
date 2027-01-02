"""Contracts for plugin identification and game-stage preparation."""

from __future__ import annotations

import re
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import asdict, dataclass
from graphlib import CycleError, TopologicalSorter
from typing import Any, Protocol

from .serialization import ensure_json_like
from .version import parse_version

FAMILY_CATALOG = {
    "presentation": ("Présentation", {}),
    "interactive_activity": ("Activité interactive", {}),
    "contribution": (
        "Contribution",
        {"collaboration": "Collaboration", "form": "Formulaire"},
    ),
    "restitution": ("Restitution", {}),
}
_FIELD_ID = re.compile(r"[A-Za-z0-9]{1,40}")
_PLUGIN_ID = re.compile(r"(?=.*[a-z0-9])[a-z0-9_]{1,40}")
_CANONICAL_OPTIONS = {"timer", "contest", "final_results"}
_FIELD_TYPES = {"text", "integer", "checkbox", "markdown", "select", "canonical"}

type ChoiceSources = Mapping[str, tuple[str, ...]]


@dataclass(frozen=True)
class FieldCondition:
    field_id: str
    equals: bool | str

    def __post_init__(self) -> None:
        if not isinstance(self.field_id, str) or not _FIELD_ID.fullmatch(self.field_id):
            raise ValueError("Invalid condition field_id.")
        if type(self.equals) not in (str, bool):
            raise ValueError("A condition must compare a string or boolean.")


@dataclass(frozen=True)
class ConfigurationField:
    id: str
    label: str
    type: str
    required: bool = False
    default: bool | int | str | None = None
    placeholder: str | None = None
    min: int | None = None
    max: int | None = None
    choices: tuple[str, ...] | None = None
    choice_source: str | None = None
    option: str | None = None
    visible_if: FieldCondition | None = None
    allows_answer_changes: bool | None = None
    advances_when_all_answered: bool | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not _FIELD_ID.fullmatch(self.id):
            raise ValueError(f"Invalid field id: {self.id!r}.")
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError(f"{self.id}: label must be a non-empty string.")
        if not isinstance(self.type, str) or self.type not in _FIELD_TYPES:
            raise ValueError(f"{self.id}: unknown field type.")
        if type(self.required) is not bool:
            raise ValueError(f"{self.id}: required must be a boolean.")
        if self.visible_if is not None and not isinstance(
            self.visible_if, FieldCondition
        ):
            raise ValueError(f"{self.id}: invalid visibility condition.")
        self._validate_type_properties()
        if self.default is not None and not self.accepts(self.default):
            raise ValueError(
                f"{self.id}: default does not match the field constraints."
            )

    def _validate_type_properties(self) -> None:
        for value in (self.allows_answer_changes, self.advances_when_all_answered):
            if value is not None and (
                type(value) is not bool
                or self.type != "canonical"
                or self.option != "timer"
            ):
                raise ValueError(f"{self.id}: invalid timer capability.")
        if self.placeholder is not None and (
            self.type not in {"text", "markdown"}
            or not isinstance(self.placeholder, str)
        ):
            raise ValueError(f"{self.id}: invalid placeholder.")
        for bound in (self.min, self.max):
            if bound is not None and (self.type != "integer" or type(bound) is not int):
                raise ValueError(
                    f"{self.id}: only integer fields accept integer bounds."
                )
        if self.min is not None and self.max is not None and self.min > self.max:
            raise ValueError(f"{self.id}: min must be less than or equal to max.")
        if self.type == "select":
            if (self.choices is None) == (self.choice_source is None):
                raise ValueError(f"{self.id}: specify choices or choice_source.")
            if self.choices is not None and (
                not isinstance(self.choices, tuple)
                or not all(isinstance(choice, str) for choice in self.choices)
                or len(set(self.choices)) != len(self.choices)
            ):
                raise ValueError(f"{self.id}: choices must be distinct strings.")
            if self.choice_source is not None and (
                not isinstance(self.choice_source, str) or not self.choice_source
            ):
                raise ValueError(f"{self.id}: invalid choice_source.")
        elif self.choices is not None or self.choice_source is not None:
            raise ValueError(f"{self.id}: choices require a select field.")
        if self.type == "canonical":
            if (
                not isinstance(self.option, str)
                or self.option not in _CANONICAL_OPTIONS
            ):
                raise ValueError(f"{self.id}: unknown canonical option.")
            if self.required or self.default is not None or self.visible_if is not None:
                raise ValueError(
                    f"{self.id}: the engine defines canonical field rules."
                )
        elif self.option is not None:
            raise ValueError(f"{self.id}: option requires a canonical field.")

    def accepts(
        self, value: object, choice_sources: ChoiceSources | None = None
    ) -> bool:
        if self.type == "text":
            return isinstance(value, str) and len(value) <= 300
        if self.type == "markdown":
            return isinstance(value, str)
        if self.type == "integer":
            return (
                type(value) is int
                and (self.min is None or value >= self.min)
                and (self.max is None or value <= self.max)
            )
        if self.type == "checkbox" or self.option in {"contest", "final_results"}:
            return type(value) is bool
        if self.type == "select":
            choices = self.choices
            if self.choice_source is not None and choice_sources is not None:
                choices = choice_sources[self.choice_source]
            return isinstance(value, str) and (choices is None or value in choices)
        try:
            TimerConfiguration.from_transport_dict(value)
        except ValueError:
            return False
        return True

    @classmethod
    def from_transport_dict(cls, data: dict[str, Any]) -> ConfigurationField:
        fields = dict(data)
        if "choices" in fields:
            choices = fields["choices"]
            if not isinstance(choices, list):
                raise ValueError("choices must be a JSON array.")
            fields["choices"] = tuple(choices)
        if "visible_if" in fields:
            condition = fields["visible_if"]
            if not isinstance(condition, dict):
                raise ValueError("visible_if must be a JSON object.")
            try:
                fields["visible_if"] = FieldCondition(**condition)
            except TypeError as exc:
                raise ValueError("Invalid visibility condition fields.") from exc
        try:
            return cls(**fields)
        except TypeError as exc:
            raise ValueError("Invalid configuration field properties.") from exc

    def to_transport_dict(self) -> dict[str, Any]:
        data = {key: value for key, value in asdict(self).items() if value is not None}
        if not self.required:
            data.pop("required")
        if self.choices is not None:
            data["choices"] = list(self.choices)
        return data


@dataclass(frozen=True)
class TimerConfiguration:
    enabled: bool
    duration_seconds: int | None = None
    buffer_seconds: int = 0

    def __post_init__(self) -> None:
        if type(self.enabled) is not bool:
            raise ValueError("Timer enabled must be a boolean.")
        if self.duration_seconds is None:
            if self.enabled:
                raise ValueError("An enabled timer requires a duration.")
        elif type(self.duration_seconds) is not int or self.duration_seconds <= 0:
            raise ValueError("Timer duration must be a positive integer.")
        if type(self.buffer_seconds) is not int or self.buffer_seconds < 0:
            raise ValueError("Timer buffer must be a non-negative integer.")

    @classmethod
    def initial(
        cls,
        family: str,
        *,
        is_exam: bool,
        default_duration_seconds: int,
        allows_answer_changes: bool = False,
        advances_when_all_answered: bool = False,
    ) -> TimerConfiguration:
        buffer_seconds = (
            5 if allows_answer_changes and advances_when_all_answered else 0
        )
        return cls(
            family == "interactive_activity" and not is_exam,
            default_duration_seconds,
            buffer_seconds,
        )

    @classmethod
    def from_transport_dict(cls, data: object) -> TimerConfiguration:
        if not isinstance(data, dict):
            raise ValueError("Timer value must be a JSON object.")
        try:
            return cls(**data)
        except TypeError as exc:
            raise ValueError("Invalid timer properties.") from exc

    def to_transport_dict(self) -> dict[str, Any]:
        return {key: value for key, value in asdict(self).items() if value is not None}


@dataclass(frozen=True)
class ConfigurationIssue:
    code: str
    message: str
    field_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.code, str) or not re.fullmatch(
            r"[a-z][a-z0-9_]*", self.code
        ):
            raise ValueError("Invalid configuration error code.")
        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("A configuration error requires a message.")
        if self.field_id is not None and (
            not isinstance(self.field_id, str) or not _FIELD_ID.fullmatch(self.field_id)
        ):
            raise ValueError("Invalid configuration error field_id.")


@dataclass(frozen=True)
class ConfigurationValidation:
    errors: tuple[ConfigurationIssue, ...] = ()

    @classmethod
    def from_transport_dict(cls, data: dict[str, Any]) -> ConfigurationValidation:
        errors = data.get("errors")
        if not isinstance(errors, list) or not all(
            isinstance(item, dict) for item in errors
        ):
            raise ValueError("errors must be a JSON array of objects.")
        try:
            return cls(tuple(ConfigurationIssue(**item) for item in errors))
        except TypeError as exc:
            raise ValueError("Invalid configuration error properties.") from exc

    def to_transport_dict(self) -> dict[str, Any]:
        return {
            "errors": [
                {
                    key: value
                    for key, value in asdict(issue).items()
                    if value is not None
                }
                for issue in self.errors
            ],
        }


@dataclass(frozen=True)
class ConfigurationDescription:
    fields: tuple[ConfigurationField, ...]

    def __post_init__(self) -> None:
        self._evaluation_order()

    @classmethod
    def from_transport_dict(cls, data: dict[str, Any]) -> ConfigurationDescription:
        fields = data.get("fields")
        if not isinstance(fields, list) or not all(
            isinstance(item, dict) for item in fields
        ):
            raise ValueError("fields must be a JSON array of objects.")
        return cls(
            tuple(ConfigurationField.from_transport_dict(item) for item in fields)
        )

    def to_transport_dict(self) -> dict[str, Any]:
        return {"fields": [field.to_transport_dict() for field in self.fields]}

    def _evaluation_order(
        self, choice_sources: ChoiceSources | None = None
    ) -> tuple[ConfigurationField, ...]:
        by_id = {field.id: field for field in self.fields}
        if len({key.lower() for key in by_id}) != len(self.fields):
            raise ValueError("Field identifiers must be unique regardless of case.")
        dependencies: dict[str, tuple[str, ...]] = {}
        for field in self.fields:
            if choice_sources is not None and field.choice_source is not None:
                if field.choice_source not in choice_sources:
                    raise ValueError(f"{field.id}: unknown choice_source.")
                if field.default is not None and not field.accepts(
                    field.default, choice_sources
                ):
                    raise ValueError(f"{field.id}: default is not an allowed choice.")
            condition = field.visible_if
            if condition is None:
                dependencies[field.id] = ()
                continue
            controller = by_id.get(condition.field_id)
            if (
                controller is None
                or controller.type not in {"checkbox", "select"}
                or (
                    controller.choice_source is not None
                    and choice_sources is not None
                    and controller.choice_source not in choice_sources
                )
                or not controller.accepts(condition.equals, choice_sources)
            ):
                raise ValueError(f"{field.id}: invalid visibility condition.")
            dependencies[field.id] = (controller.id,)
        try:
            return tuple(
                by_id[key] for key in TopologicalSorter(dependencies).static_order()
            )
        except CycleError as exc:
            raise ValueError("Field visibility conditions contain a cycle.") from exc

    def validate_choice_sources(self, choice_sources: ChoiceSources) -> None:
        """Check defaults and conditions against the engine's predefined choices."""
        self._evaluation_order(choice_sources)

    def effective_values(
        self, values: Mapping[str, Any], *, use_defaults: bool = False
    ) -> tuple[dict[str, Any], frozenset[str]]:
        """Reset hidden fields and preserve unknown values for correction."""
        effective = dict(values)
        hidden: set[str] = set()
        for field in self._evaluation_order():
            condition = field.visible_if
            controller_value = effective.get(condition.field_id) if condition else None
            if condition is not None and (
                type(controller_value) is not type(condition.equals)
                or controller_value != condition.equals
            ):
                hidden.add(field.id)
                if field.default is None:
                    effective.pop(field.id, None)
                else:
                    effective[field.id] = field.default
            elif use_defaults and field.default is not None:
                effective.setdefault(field.id, field.default)
        return effective, frozenset(hidden)

    def validate(
        self, values: Mapping[str, Any], choice_sources: ChoiceSources | None = None
    ) -> ConfigurationValidation:
        sources = {} if choice_sources is None else choice_sources
        self.validate_choice_sources(sources)
        values, hidden = self.effective_values(values)
        errors: list[ConfigurationIssue] = []
        known = {field.id for field in self.fields}
        for key in values:
            if key in known:
                continue
            field_id = (
                key if isinstance(key, str) and _FIELD_ID.fullmatch(key) else None
            )
            errors.append(
                ConfigurationIssue(
                    "unknown_field", f"Unknown field: {key!r}.", field_id
                )
            )
        for field in self.fields:
            if field.id in hidden:
                continue
            if field.id not in values or (field.required and values[field.id] == ""):
                if field.required:
                    errors.append(
                        ConfigurationIssue("required", "Enter a value.", field.id)
                    )
            elif not field.accepts(values[field.id], sources):
                errors.append(
                    ConfigurationIssue(
                        "invalid_value", "Check the field value.", field.id
                    )
                )
        return ConfigurationValidation(tuple(errors))


@dataclass(frozen=True)
class PluginDeclaration:
    id: str
    name: str
    version: str
    family: str
    configuration: ConfigurationDescription
    subfamilies: tuple[str, ...] = ()
    short_description: str | None = None
    description: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not _PLUGIN_ID.fullmatch(self.id):
            raise ValueError("Invalid plugin id.")
        for field_name, limit in (("name", 200), ("version", 12)):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise ValueError(f"Invalid plugin {field_name}.")
        if parse_version(self.version) is None:
            raise ValueError("Invalid plugin version: expected MAJOR.MINOR.PATCH.")
        if not isinstance(self.family, str) or self.family not in FAMILY_CATALOG:
            raise ValueError("Unknown plugin family.")
        subfamilies = FAMILY_CATALOG[self.family][1]
        if not isinstance(self.subfamilies, tuple) or not all(
            isinstance(item, str) and item in subfamilies for item in self.subfamilies
        ):
            raise ValueError("Unknown subfamily for the declared family.")
        if len(set(self.subfamilies)) != len(self.subfamilies):
            raise ValueError("Duplicate subfamily.")
        if self.short_description is not None and (
            not isinstance(self.short_description, str)
            or len(self.short_description) > 500
        ):
            raise ValueError("Invalid short_description.")
        if self.description is not None and not isinstance(self.description, str):
            raise ValueError("Invalid description.")
        if not isinstance(self.configuration, ConfigurationDescription):
            raise ValueError("Invalid configuration description.")
        if self.family in {"presentation", "restitution"} and any(
            field.option == "contest" for field in self.configuration.fields
        ):
            raise ValueError("This family does not allow participant contests.")

    @classmethod
    def from_transport_dict(cls, data: dict[str, Any]) -> PluginDeclaration:
        fields = dict(data)
        configuration = fields.get("configuration")
        subfamilies = fields.get("subfamilies", [])
        if not isinstance(configuration, dict) or not isinstance(subfamilies, list):
            raise ValueError("Expected a configuration object and subfamilies array.")
        fields["configuration"] = ConfigurationDescription.from_transport_dict(
            configuration
        )
        fields["subfamilies"] = tuple(subfamilies)
        try:
            return cls(**fields)
        except TypeError as exc:
            raise ValueError("Invalid plugin declaration properties.") from exc

    def to_transport_dict(self) -> dict[str, Any]:
        data = {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "family": self.family,
            "configuration": self.configuration.to_transport_dict(),
        }
        if self.subfamilies:
            data["subfamilies"] = list(self.subfamilies)
        if self.short_description is not None:
            data["short_description"] = self.short_description
        if self.description is not None:
            data["description"] = self.description
        return data


@dataclass(frozen=True)
class StageConfiguration:
    values: dict[str, Any]

    def __post_init__(self) -> None:
        if not isinstance(self.values, dict):
            raise ValueError("Configuration values must be a JSON object.")
        ensure_json_like(self.values, "configuration values")
        object.__setattr__(self, "values", deepcopy(self.values))

    def to_transport_dict(self) -> dict[str, Any]:
        return {"values": deepcopy(self.values)}

    @classmethod
    def from_transport_dict(cls, data: dict[str, Any]) -> StageConfiguration:
        return cls(data.get("values"))


@dataclass(frozen=True)
class ConfigurationCorrectionRequest:
    previous_version: str
    configuration: StageConfiguration

    def __post_init__(self) -> None:
        if (
            not isinstance(self.previous_version, str)
            or not self.previous_version.strip()
            or len(self.previous_version) > 12
        ):
            raise ValueError("Invalid previous plugin version.")
        if not isinstance(self.configuration, StageConfiguration):
            raise ValueError("Invalid saved configuration.")
        object.__setattr__(
            self, "configuration", StageConfiguration(self.configuration.values)
        )

    @classmethod
    def from_transport_dict(
        cls, data: dict[str, Any]
    ) -> ConfigurationCorrectionRequest:
        configuration = data.get("configuration")
        if not isinstance(configuration, dict):
            raise ValueError("Expected a saved configuration object.")
        return cls(
            data.get("previous_version"),
            StageConfiguration.from_transport_dict(configuration),
        )

    def to_transport_dict(self) -> dict[str, Any]:
        return {
            "previous_version": self.previous_version,
            "configuration": self.configuration.to_transport_dict(),
        }


class PreparationPlugin(Protocol):
    """Identification and configuration API used before a session exists."""

    def get_declaration(self) -> PluginDeclaration:
        """Declare the plugin and its fields at startup."""
        ...

    def describe_configuration(
        self, saved_configuration: StageConfiguration
    ) -> ConfigurationDescription:
        """Describe the editor when an existing stage is opened."""
        ...

    def validate_configuration(
        self, configuration: StageConfiguration
    ) -> ConfigurationValidation:
        """Return all business errors for the supplied configuration."""
        ...


class ConfigurationCorrector(PreparationPlugin, Protocol):
    """Optional conversion API for a plugin that handles older configurations."""

    def propose_configuration_correction(
        self, request: ConfigurationCorrectionRequest
    ) -> StageConfiguration | None:
        """Propose a complete replacement for the engine to verify before saving."""
        ...
