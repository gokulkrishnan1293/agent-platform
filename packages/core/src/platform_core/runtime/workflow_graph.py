"""Compile an application version's workflow: one node per step, edges from `after`, joins where several meet.

validate_input → steps (in parallel where `after` allows) → validate_output. A step waiting for several steps
starts once all of them have finished (docs/09-applications.md#order-linear-and-parallel).
"""

from typing import Any

from jsonschema import Draft202012Validator
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from platform_core.authoring.applications import last_steps, waits_for
from platform_core.definitions.applications import ApplicationDefinition, WorkflowStep
from platform_core.runtime.fanout import StepRunner, Work
from platform_core.runtime.state import State, StepFailure, resolve
from platform_core.runtime.workflow_fanout import WorkflowFanOut
from platform_core.runtime.workflow_state import WorkflowState


class WorkflowSingle:
    def __init__(self, step: WorkflowStep, execute: StepRunner) -> None:
        self.step, self.execute = step, execute

    async def run(self, state: WorkflowState) -> dict[str, Any]:
        try:
            args = {k: resolve(state, v) for k, v in (self.step.inputs or {}).items()}  # type: ignore[arg-type]
            output = await self.execute(self.step, args, None)
        except StepFailure as failure:
            failure.step_id = failure.step_id or self.step.id
            raise
        return {"steps": {self.step.id: output}}


def build_workflow_graph(
    definition: ApplicationDefinition,
    execute: StepRunner,
    checkpointer: BaseCheckpointSaver[Any] | None = None,
) -> CompiledStateGraph[WorkflowState, None, WorkflowState, WorkflowState]:
    graph = StateGraph(WorkflowState)
    waits = waits_for(list(definition.steps))

    def validate_input(state: WorkflowState) -> dict[str, Any]:
        Draft202012Validator(definition.input_schema).validate(state["input"])
        return {}

    def validate_output(state: WorkflowState) -> dict[str, Any]:
        output = _output(definition, last_steps(waits), state)
        Draft202012Validator(definition.output_schema).validate(output)
        return {"output": output}

    graph.add_node("validate_input", validate_input)
    graph.add_edge(START, "validate_input")
    ends: dict[str, str] = {}
    for step in definition.steps:
        gate = f"gate-{step.id}"
        graph.add_node(gate, _pass)
        sources = [ends[name] for name in waits[step.id]] or ["validate_input"]
        graph.add_edge(sources if len(sources) > 1 else sources[0], gate)
        if step.for_each:
            fan = WorkflowFanOut(step, execute)
            graph.add_node(fan.worker, fan.run_item, input_schema=Work)
            graph.add_node(fan.join, fan.collect)  # type: ignore[type-var]
            graph.add_conditional_edges(gate, fan.dispatch, [fan.worker, fan.join])
            graph.add_edge(fan.worker, fan.join)
            ends[step.id] = fan.join
        else:
            graph.add_node(f"step-{step.id}", WorkflowSingle(step, execute).run)
            graph.add_edge(gate, f"step-{step.id}")
            ends[step.id] = f"step-{step.id}"
    last = [ends[name] for name in last_steps(waits)]
    graph.add_node("validate_output", validate_output)
    graph.add_edge(last if len(last) > 1 else last[0], "validate_output")
    graph.add_edge("validate_output", END)
    return graph.compile(checkpointer=checkpointer)


def _pass(state: WorkflowState) -> dict[str, Any]:
    return {}


def _output(definition: ApplicationDefinition, last: list[str], state: WorkflowState) -> Any:
    view: State = {"input": state["input"], "steps": state.get("steps", {})}
    if definition.output is None:
        return resolve(view, f"$steps.{last[0]}")
    if isinstance(definition.output, str):
        return resolve(view, definition.output)
    return {key: resolve(view, ref) for key, ref in definition.output.items()}
