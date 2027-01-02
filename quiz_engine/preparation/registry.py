"""Discovery and validation of preparation plugins."""

import logging
from collections.abc import Callable
from concurrent.futures import Future
from importlib.metadata import entry_points
from threading import Lock, Thread
from typing import TypeVar

from quiz_engine.contracts.preparation import (
    ChoiceSources,
    PluginDeclaration,
    PreparationPlugin,
)
from quiz_engine.contracts.serialization import dump_model

Result = TypeVar("Result")
logger = logging.getLogger(__name__)


class PreparationRegistry:
    def __init__(
        self,
        plugins: list[PreparationPlugin],
        *,
        choice_sources: ChoiceSources | None = None,
        timeout_seconds: float = 5.0,
        _errors: list[str] | None = None,
        _entry_names: list[str] | None = None,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.choice_sources = dict(choice_sources or {})
        self._running: dict[str, Future] = {}
        self._mutex = Lock()
        self.plugins: dict[str, PreparationPlugin] = {}
        self.declarations: dict[str, PluginDeclaration] = {}
        errors = [] if _errors is None else _errors
        for index, plugin in enumerate(plugins):
            label = (
                _entry_names[index]
                if _entry_names is not None
                else type(plugin).__name__
            )
            entry_label = label
            logger.info("Plugin %s: checking preparation entry point", entry_label)
            missing = [
                name
                for name in (
                    "get_declaration",
                    "describe_configuration",
                    "validate_configuration",
                )
                if not callable(getattr(plugin, name, None))
            ]
            if missing:
                error = f"{label}: missing required methods: {', '.join(missing)}"
                errors.append(error)
                logger.error("Plugin %s: %s", label, error)
            if "get_declaration" in missing:
                logger.error("Plugin %s: declaration checks blocked", label)
                continue
            try:
                declaration = self.call(
                    f"identification:{index}", plugin.get_declaration
                )
                if not isinstance(declaration, PluginDeclaration):
                    raise ValueError("invalid declaration")
                label = declaration.id

                def validate_transport(declaration=declaration):
                    return PluginDeclaration.from_transport_dict(
                        dump_model(declaration)
                    )

                declaration = self.call(f"declaration-json:{index}", validate_transport)
                declaration.configuration.validate_choice_sources(self.choice_sources)
                if declaration.id in self.plugins:
                    raise ValueError(f"duplicate plugin identifier: {declaration.id}")
                if not missing:
                    self.plugins[declaration.id] = plugin
                    self.declarations[declaration.id] = declaration
                    logger.info(
                        "Plugin %s (entry point %s): checks passed", label, entry_label
                    )
            except Exception as exc:
                reason = (
                    "identification exceeded deadline"
                    if isinstance(exc, TimeoutError)
                    else str(exc) or type(exc).__name__
                )
                error = f"{label}: {reason}"
                errors.append(error)
                logger.error(
                    "Plugin %s (entry point %s): %s; "
                    "declaration-dependent checks blocked",
                    label,
                    entry_label,
                    reason,
                )
        if errors:
            logger.error("Plugin startup failed: %s", "; ".join(errors))
            raise ValueError("Plugin startup failed: " + "; ".join(errors))
        logger.info("Plugin startup checks passed: %d plugin(s)", len(plugins))

    def call(self, plugin_id: str, action: Callable[[], Result]) -> Result:
        """Wait for one exchange without queueing behind a stalled plugin."""
        with self._mutex:
            previous = self._running.get(plugin_id)
            if previous is not None and not previous.done():
                raise TimeoutError("The plugin is still processing a previous request.")
            future: Future[Result] = Future()
            self._running[plugin_id] = future

            def execute() -> None:
                try:
                    future.set_result(action())
                except BaseException as exc:
                    future.set_exception(exc)

            Thread(target=execute, daemon=True).start()
        return future.result(timeout=self.timeout_seconds)

    def snapshot(self) -> dict:
        """Return the validated declarations, without serializing plugin objects."""
        return {
            plugin_id: declaration.to_transport_dict()
            for plugin_id, declaration in self.declarations.items()
        }

    @classmethod
    def from_snapshot(
        cls,
        declarations: dict,
        plugins: dict,
        *,
        choice_sources: ChoiceSources | None = None,
        timeout_seconds: float = 5.0,
    ) -> "PreparationRegistry":
        """Restore validated declarations for already loaded worker instances."""
        if set(declarations) != set(plugins):
            raise ValueError("Worker plugin set differs from validated startup.")
        registry = cls(
            [], choice_sources=choice_sources, timeout_seconds=timeout_seconds
        )
        for plugin_id, data in declarations.items():
            declaration = PluginDeclaration.from_transport_dict(data)
            if declaration.id != plugin_id:
                raise ValueError("Worker declaration identifier mismatch.")
            declaration.configuration.validate_choice_sources(registry.choice_sources)
            registry.plugins[plugin_id] = plugins[plugin_id]
            registry.declarations[plugin_id] = declaration
        return registry

    def worker_manifest(self) -> dict:
        """Associate validated declarations with their installation entry points."""
        if set(getattr(self, "entry_names", {})) != set(self.declarations):
            raise ValueError("Registry was not created by entry point discovery.")
        return {
            "declarations": self.snapshot(),
            "entry_names": self.entry_names.copy(),
        }

    @classmethod
    def load_worker_manifest(
        cls,
        manifest: dict,
        *,
        choice_sources: ChoiceSources | None = None,
        timeout_seconds: float = 5.0,
    ) -> "PreparationRegistry":
        """Load worker instances without rerunning the identification campaign."""
        declarations = manifest["declarations"]
        entry_names = manifest["entry_names"]
        if set(declarations) != set(entry_names):
            raise ValueError("Invalid worker manifest.")
        entries = list(entry_points(group="quiz_engine.preparation_plugins"))
        by_name = {}
        for entry in entries:
            if entry.name in by_name:
                raise ValueError("Duplicate plugin entry point name.")
            by_name[entry.name] = entry
        if set(by_name) != set(entry_names.values()) or len(by_name) != len(
            entry_names
        ):
            raise ValueError("Worker plugin set differs from validated startup.")
        loader = cls([], choice_sources=choice_sources, timeout_seconds=timeout_seconds)
        plugins = {
            plugin_id: loader.call(
                f"worker-load:{plugin_id}",
                lambda entry=by_name[name]: entry.load()(),
            )
            for plugin_id, name in entry_names.items()
        }
        return cls.from_snapshot(
            declarations,
            plugins,
            choice_sources=choice_sources,
            timeout_seconds=timeout_seconds,
        )

    @classmethod
    def discover(
        cls,
        *,
        choice_sources: ChoiceSources | None = None,
        timeout_seconds: float = 5.0,
    ) -> "PreparationRegistry":
        plugins = []
        entry_names = []
        errors = []
        loader = cls([], choice_sources=choice_sources, timeout_seconds=timeout_seconds)
        for index, entry in enumerate(
            entry_points(group="quiz_engine.preparation_plugins")
        ):
            try:
                plugin = loader.call(
                    f"load:{index}", lambda entry=entry: entry.load()()
                )
                plugins.append(plugin)
                entry_names.append(entry.name)
            except Exception as exc:
                reason = (
                    "loading exceeded deadline"
                    if isinstance(exc, TimeoutError)
                    else str(exc) or type(exc).__name__
                )
                errors.append(f"{entry.name}: load failed: {reason}")
                logger.error(
                    "Plugin %s: load failed: %s; identification and "
                    "protocol checks blocked",
                    entry.name,
                    reason,
                )
        if len(set(entry_names)) != len(entry_names):
            errors.append("Duplicate plugin entry point name.")
        registry = cls(
            plugins,
            choice_sources=choice_sources,
            timeout_seconds=timeout_seconds,
            _errors=errors,
            _entry_names=entry_names,
        )
        registry.entry_names = dict(zip(registry.plugins, entry_names, strict=True))
        return registry
