"""Discovery and validation of preparation plugins."""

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


class PreparationRegistry:
    def __init__(
        self,
        plugins: list[PreparationPlugin],
        *,
        choice_sources: ChoiceSources | None = None,
    ) -> None:
        self.timeout_seconds = 5.0
        self.choice_sources = dict(choice_sources or {})
        self._running: dict[str, Future] = {}
        self._mutex = Lock()
        self.plugins: dict[str, PreparationPlugin] = {}
        self.declarations: dict[str, PluginDeclaration] = {}
        for plugin in plugins:
            declaration = plugin.get_declaration()
            if not isinstance(declaration, PluginDeclaration):
                raise ValueError("A plugin returned an invalid declaration.")
            declaration.configuration.validate_choice_sources(self.choice_sources)
            if declaration.id in self.plugins:
                raise ValueError(f"Duplicate preparation plugin: {declaration.id}")
            self.plugins[declaration.id] = plugin
            self.declarations[declaration.id] = declaration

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
        cls, *, choice_sources: ChoiceSources | None = None
    ) -> "PreparationRegistry":
        plugins = []
        for entry in entry_points(group="quiz_engine.preparation_plugins"):
            try:
                plugins.append(entry.load()())
            except Exception as exc:
                raise RuntimeError(f"Unable to start plugin {entry.name}") from exc
        return cls(plugins, choice_sources=choice_sources)
