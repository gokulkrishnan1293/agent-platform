import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any

from platform_core.registry import Deadline, RegisteredTool, ToolContext, ToolError, call_tool
from platform_core.runtime.state import StepFailure

Emit = Callable[[str, dict[str, Any], str | None, int | None, str | None], str]


@dataclass
class Trace:
    emit: Emit
    step: str
    index: int | None
    parent: str | None = None

    def write(self, kind: str, **data: Any) -> str:
        return self.emit(kind, data, self.step, self.index, self.parent)

    async def tool(
        self, tool: RegisteredTool, args: dict[str, Any], ctx: ToolContext, caller: str
    ) -> dict[str, Any]:
        started = time.monotonic()
        logs: list[dict[str, Any]] = []

        def log(level: str, message: str, data: dict[str, Any]) -> None:
            logs.append(dict(level=level, message=message, data=data))

        context = replace(
            ctx, deadline=Deadline.after(min(ctx.deadline.remaining(), tool.timeout_s)), log_sink=log
        )
        fields = dict(tool=tool.name, version=tool.version, args=args, called_by=caller)
        try:
            result = await call_tool(tool, args, context)
        except ToolError as error:
            self.write(
                "tool_call",
                **fields,
                status="error",
                error=error.message,
                duration_ms=int((time.monotonic() - started) * 1000),
            )
            raise StepFailure(error.code, error.message) from error
        event = self.write(
            "tool_call",
            **fields,
            status="ok",
            result=result.output,
            result_summary=", ".join(result.output),
            duration_ms=result.duration_ms,
        )
        for entry in logs:
            self.emit("log", entry, self.step, self.index, event)
        return result.output
