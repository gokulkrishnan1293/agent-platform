import asyncio
import time
from dataclasses import dataclass, field
from typing import Any

from platform_core.config import Settings
from platform_core.definitions.agents import AgentDefinition, Step, ToolStep, item_collections
from platform_core.definitions.common import ToolRef, effective_model
from platform_core.models import OktaTokenSource
from platform_core.registry import RegisteredTool, ToolContext, ToolRegistry
from platform_core.runtime.context import step_context
from platform_core.runtime.loop import run_loop
from platform_core.runtime.memory_tools import MemoryAccess
from platform_core.runtime.state import StepFailure
from platform_core.runtime.streaming import Publish
from platform_core.runtime.trace import Emit, Trace


@dataclass
class Runner:
    definition: AgentDefinition
    skills: dict[str, dict[str, str]]
    registry: ToolRegistry
    context: ToolContext
    settings: Settings
    tokens: OktaTokenSource
    emit: Emit
    memory: list[dict[str, Any]] = field(default_factory=list)
    """Items `load_memory` recalled for this run; restored from the checkpoint on resume."""
    memory_access: MemoryAccess | None = None
    """The memory tools for this run; None when none is offered."""
    publish: Publish | None = None
    """Sends model-call deltas to the run's listeners; None when nobody may see them (eval runs)."""

    def lookup(self, ref: ToolRef) -> RegisteredTool:
        tool = self.registry.get(ref.name, ref.version)
        if not tool:
            raise StepFailure("missing_tool", f"Missing tool {ref.name}@{ref.version}")
        return tool

    async def execute(self, step: Step, args: dict[str, Any], index: int | None) -> Any:
        start = time.monotonic()
        trace = Trace(self.emit, step.id, index)
        trace.parent = trace.write("step_started", type=step.type, inputs=args)
        try:
            output = await self._invoke(step, args, trace)
        except (TimeoutError, StepFailure) as exc:
            failure = exc if isinstance(exc, StepFailure) else StepFailure("limit_exceeded", "Step timed out")
            failure.step_id = step.id
            trace.write("error", code=failure.code, message=str(failure))
            trace.write("step_finished", status="failed", duration_ms=int((time.monotonic() - start) * 1000))
            raise failure from None
        trace.write(
            "step_finished",
            output=output,
            status="succeeded",
            duration_ms=int((time.monotonic() - start) * 1000),
        )
        return output

    async def _invoke(self, step: Step, args: dict[str, Any], trace: Trace) -> Any:
        if isinstance(step, ToolStep):
            return await trace.tool(self.lookup(step.tool), args, self.context, "step")
        model = effective_model(self.definition.model, step.model)
        tools = {ref.name: self.lookup(ref) for ref in step.tools or []}
        collections = item_collections(self.definition.output_schema)
        skill = self.skills[step.id]
        start = step_context(step, args, skill["body"], self.memory, collections, self.memory_access)
        async with asyncio.timeout(step.limits.timeout_s if step.limits else None):
            return await run_loop(
                step,
                start,
                model,
                skill,
                tools,
                trace,
                self.context,
                self.settings,
                self.tokens,
                self.publish,
            )
