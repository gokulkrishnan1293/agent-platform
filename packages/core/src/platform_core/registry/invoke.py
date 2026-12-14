"""Calling a registered tool: validate input, run under the deadline, validate output."""

import asyncio
import time
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from platform_core.registry.context import ToolContext
from platform_core.registry.errors import ToolError
from platform_core.registry.registered_tool import RegisteredTool


@dataclass(frozen=True)
class ToolResult:
    output: dict[str, Any]
    duration_ms: int


async def _run(tool: RegisteredTool, inp: Any, ctx: ToolContext) -> Any:
    if tool.is_async:
        return await tool.fn(inp, ctx)
    return await asyncio.to_thread(tool.fn, inp, ctx)


async def call_tool(tool: RegisteredTool, args: dict[str, Any], ctx: ToolContext) -> ToolResult:
    """The tool's output as JSON. Every failure is a ToolError."""
    try:
        inp = tool.input_model.model_validate(args)
    except ValidationError as error:
        raise ToolError("invalid_input", "input does not match the tool's schema", error.errors()) from None
    started = time.monotonic()
    try:
        out = await asyncio.wait_for(_run(tool, inp, ctx), timeout=ctx.deadline.remaining())
    except TimeoutError:
        raise ToolError("tool_timeout", f"{tool.key} ran past its deadline") from None
    except ToolError:
        raise
    except Exception as error:
        raise ToolError("tool_failed", f"{type(error).__name__}: {error}") from error
    if not isinstance(out, tool.output_model):
        raise ToolError("invalid_output", f"{tool.key} returned {type(out).__name__}")
    duration_ms = int((time.monotonic() - started) * 1000)
    return ToolResult(output=out.model_dump(mode="json"), duration_ms=duration_ms)
