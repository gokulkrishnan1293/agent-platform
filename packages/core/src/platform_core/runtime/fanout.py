"""Fan out via Send, then restore input order at the superstep barrier."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any, TypedDict

from langgraph.types import Overwrite, Send

from platform_core.definitions.agents import StepBase
from platform_core.definitions.applications import WorkflowStepBase
from platform_core.runtime.state import Part, State, StepFailure, resolve


class Work(TypedDict):
    index: int
    args: dict[str, Any]
    error: str | None


StepRunner = Callable[[Any, dict[str, Any], int | None], Awaitable[Any]]
"""Runs one step (an agent's or a workflow's) for one element."""


class FanOut:
    def __init__(self, step: StepBase | WorkflowStepBase, execute: StepRunner) -> None:
        self.step = step
        self.execute = execute
        self.slots = asyncio.Semaphore(step.max_concurrency)
        self.worker = f"item-{step.id}"
        self.join = f"join-{step.id}"

    def dispatch(self, state: State) -> list[Send] | str:
        items = resolve(state, self.step.for_each)
        if not isinstance(items, list):
            raise StepFailure("invalid_input", f"{self.step.for_each} must be an array")
        return [Send(self.worker, self.work(state, item, i)) for i, item in enumerate(items)] or self.join

    def work(self, state: State, item: Any, index: int) -> Work:
        # Send only the resolved arguments, not a copy of the entire run per element.
        try:
            args = {k: resolve(state, v, item, index) for k, v in (self.step.inputs or {}).items()}
        except StepFailure as error:
            return Work(index=index, args={}, error=str(error))
        return Work(index=index, args=args, error=None)

    async def run_item(self, state: Work) -> State:
        index = state["index"]
        try:
            if state["error"]:
                raise StepFailure("bad_reference", state["error"])
            async with self.slots:
                result = await self.execute(self.step, state["args"], index)
        except StepFailure as error:
            error.step_id = self.step.id
            if self.step.on_item_error == "fail":
                raise
            detail = dict(step_id=self.step.id, item_index=index, code=error.code, message=str(error))
            return State(parts=[Part(index=index, value=None)], errors=[detail])
        return State(parts=[Part(index=index, value=result)])

    def collect(self, state: State) -> dict[str, Any]:
        parts = sorted(state.get("parts", []), key=lambda part: part["index"])
        results = [part["value"] for part in parts]
        return {"steps": {**state.get("steps", {}), self.step.id: results}, "parts": Overwrite([])}
