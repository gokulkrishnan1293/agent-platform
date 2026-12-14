"""Step execution boundary for the graph."""

from collections.abc import Awaitable, Callable
from typing import Any

from platform_core.definitions.agents import Step, ToolStep
from platform_core.registry import ToolContext, ToolError, ToolRegistry, call_tool
from platform_core.runtime.state import StepFailure

Executor = Callable[[Step, dict[str, Any], int | None], Awaitable[Any]]


def tool_executor(registry: ToolRegistry, context: ToolContext) -> Executor:
    """Execute a step from a snapshot with exact tool versions."""

    async def execute(step: Step, args: dict[str, Any], index: int | None) -> Any:
        if not isinstance(step, ToolStep):
            raise StepFailure("unsupported_step", "Agent steps require a model executor")
        ref = step.tool
        tool = registry.get(ref.name, ref.version)
        if tool is None:
            raise StepFailure("missing_tool", f"Missing tool {ref.name}@{ref.version}")
        try:
            return (await call_tool(tool, args, context)).output
        except ToolError as error:
            raise StepFailure(error.code, error.message) from error

    return execute
