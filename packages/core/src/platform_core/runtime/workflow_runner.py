"""Runs one workflow step: a tool step calls its tool; an agent step runs its pinned agent as a child run."""

import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from platform_core.definitions.applications import WorkflowAgentStep, WorkflowToolStep
from platform_core.registry import ToolContext, ToolRegistry
from platform_core.runtime.state import StepFailure
from platform_core.runtime.trace import Emit, Trace


class ChildFailed(StepFailure):
    """A child run ended without succeeding; `run_id` says which."""

    def __init__(self, run_id: str, code: str, message: str) -> None:
        super().__init__(code, message)
        self.run_id = run_id


StartChild = Callable[[WorkflowAgentStep, dict[str, Any], int | None], Awaitable[tuple[str, Any]]]
"""Runs (or, on resume, finds) the step's child run; returns its id and output, or raises ChildFailed."""


@dataclass
class WorkflowRunner:
    registry: ToolRegistry
    context: ToolContext
    emit: Emit
    start_child: StartChild

    async def execute(
        self, step: WorkflowAgentStep | WorkflowToolStep, args: dict[str, Any], index: int | None
    ) -> Any:
        started = time.monotonic()
        trace = Trace(self.emit, step.id, index)
        trace.parent = trace.write("step_started", type=step.type, inputs=args)
        child: dict[str, str] = {}
        try:
            if isinstance(step, WorkflowToolStep):
                tool = self.registry.get(step.tool.name, step.tool.version)
                if tool is None:
                    raise StepFailure("missing_tool", f"Missing tool {step.tool.name}@{step.tool.version}")
                output = await trace.tool(tool, args, self.context, "step")
            else:
                run_id, output = await self.start_child(step, args, index)
                child = {"child_run_id": run_id}
        except StepFailure as failure:
            failure.step_id = step.id
            child = {"child_run_id": failure.run_id} if isinstance(failure, ChildFailed) else child
            trace.write("error", code=failure.code, message=str(failure))
            trace.write("step_finished", status="failed", duration_ms=_ms(started), **child)
            raise
        trace.write("step_finished", output=output, status="succeeded", duration_ms=_ms(started), **child)
        return output


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)
