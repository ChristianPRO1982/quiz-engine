"""Discovery and validation of preparation plugins."""

from importlib.metadata import entry_points

from quiz_engine.contracts.preparation import PluginDeclaration, PreparationPlugin


class PreparationRegistry:
    def __init__(self, plugins: list[PreparationPlugin]) -> None:
        self.plugins: dict[str, PreparationPlugin] = {}
        self.declarations: dict[str, PluginDeclaration] = {}
        for plugin in plugins:
            declaration = plugin.get_declaration()
            if not isinstance(declaration, PluginDeclaration):
                raise ValueError("A plugin returned an invalid declaration.")
            declaration.configuration.validate_choice_sources({})
            if declaration.id in self.plugins:
                raise ValueError(f"Duplicate preparation plugin: {declaration.id}")
            self.plugins[declaration.id] = plugin
            self.declarations[declaration.id] = declaration

    @classmethod
    def discover(cls) -> "PreparationRegistry":
        plugins = []
        for entry in entry_points(group="quiz_engine.preparation_plugins"):
            try:
                plugins.append(entry.load()())
            except Exception as exc:
                raise RuntimeError(f"Unable to start plugin {entry.name}") from exc
        return cls(plugins)
