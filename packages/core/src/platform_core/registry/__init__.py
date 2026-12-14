"""Tool registration: `@tool`, ToolContext, the registry and calling a tool (docs/04-tools.md)."""

from platform_core.registry.context import Deadline, LogSink, ToolContext
from platform_core.registry.decorator import tool
from platform_core.registry.discover import import_all
from platform_core.registry.errors import ToolError
from platform_core.registry.invoke import ToolResult, call_tool
from platform_core.registry.registered_tool import RegisteredTool
from platform_core.registry.registry import REGISTRY, DuplicateTool, ToolRegistry

__all__ = [
    "REGISTRY",
    "Deadline",
    "DuplicateTool",
    "LogSink",
    "RegisteredTool",
    "ToolContext",
    "ToolError",
    "ToolRegistry",
    "ToolResult",
    "call_tool",
    "import_all",
    "tool",
]
