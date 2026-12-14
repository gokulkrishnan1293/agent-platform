"""The set of tools registered in this process."""

from platform_core.registry.registered_tool import RegisteredTool


class DuplicateTool(ValueError):
    """Two functions registered the same name@version."""


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    def add(self, tool: RegisteredTool) -> None:
        existing = self._tools.get(tool.key)
        if existing is not None and existing.fn is not tool.fn:
            raise DuplicateTool(f"{tool.key} is registered twice")
        self._tools[tool.key] = tool

    def get(self, name: str, version: str) -> RegisteredTool | None:
        return self._tools.get(f"{name}@{version}")

    def all(self) -> list[RegisteredTool]:
        return sorted(self._tools.values(), key=lambda t: (t.name, t.version))


REGISTRY = ToolRegistry()
"""The process-wide registry that `@tool` adds to by default."""
