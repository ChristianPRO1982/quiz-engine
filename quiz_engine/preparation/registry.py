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
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.choice_sources = dict(choice_sources or {})
        self._running: dict[str, Future] = {}
        self._mutex = Lock()
        self.plugins: dict[str, PreparationPlugin] = {}
        self.declarations: dict[str, PluginDeclaration] = {}
        errors = [] if _errors is None else _errors
        for index, plugin in enumerate(plugins):
            label = getattr(plugin, "_startup_name", type(plugin).__name__)
            try:
                declaration = self.call(
                    f"identification:{index}", plugin.get_declaration
                )
                if not isinstance(declaration, PluginDeclaration):
                    raise ValueError("invalid declaration")
                label = declaration.id
                declaration.configuration.validate_choice_sources(self.choice_sources)
                missing = [
                    name
                    for name in ("describe_configuration", "validate_configuration")
                    if not callable(getattr(plugin, name, None))
                ]
                if missing:
                    raise ValueError(f"missing required methods: {', '.join(missing)}")
                if declaration.id in self.plugins:
                    raise ValueError(f"duplicate plugin identifier: {declaration.id}")
                self.plugins[declaration.id] = plugin
                self.declarations[declaration.id] = declaration
                logger.info("Plugin %s: identification succeeded", label)
            except Exception as exc:
                reason = (
                    "identification exceeded deadline"
                    if isinstance(exc, TimeoutError)
                    else str(exc) or type(exc).__name__
                )
                error = f"{label}: {reason}"
                errors.append(error)
                logger.error("Plugin %s: %s", label, reason)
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

    @classmethod
    def discover(
        cls,
        *,
        choice_sources: ChoiceSources | None = None,
        timeout_seconds: float = 5.0,
    ) -> "PreparationRegistry":
        plugins = []
        errors = []
        for entry in entry_points(group="quiz_engine.preparation_plugins"):
            try:
                plugins.append(entry.load()())
            except Exception as exc:
                reason = str(exc) or type(exc).__name__
                errors.append(f"{entry.name}: load failed: {reason}")
                logger.error("Plugin %s: load failed: %s", entry.name, reason)
        return cls(
            plugins,
            choice_sources=choice_sources,
            timeout_seconds=timeout_seconds,
            _errors=errors,
        )
