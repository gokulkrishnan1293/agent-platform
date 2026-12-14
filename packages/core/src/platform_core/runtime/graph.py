"""Compile one validated, pinned definition per run. Resume with the same thread id and input None."""

from typing import Any

from jsonschema import Draft202012Validator
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from platform_core.definitions.agents import AgentDefinition, Step
from platform_core.runtime.execute import Executor
from platform_core.runtime.fanout import FanOut, Work
from platform_core.runtime.state import State, StepFailure, resolve


class Single:
    def __init__(self, step: Step, execute: Executor) -> None:
        self.step = step
        self.execute = execute

    async def run(self, state: State) -> State:
        try:
            args = {k: resolve(state, v) for k, v in (self.step.inputs or {}).items()}
        except StepFailure as failure:
            failure.step_id = self.step.id
            raise
        output = await self.execute(self.step, args, None)
        return State(steps={**state.get("steps", {}), self.step.id: output})


def build_graph(
    definition: AgentDefinition, execute: Executor, checkpointer: BaseCheckpointSaver[Any] | None = None
) -> CompiledStateGraph[State, None, State, State]:
    graph = StateGraph(State)

    def validate_input(state: State) -> State:
        Draft202012Validator(definition.input_schema).validate(state["input"])
        return State(steps={})

    def validate_output(state: State) -> State:
        ref = definition.output or f"$steps.{definition.steps[-1].id}"
        output = resolve(state, ref)
        Draft202012Validator(definition.output_schema).validate(output)
        return State(output=output)

    graph.add_node("validate_input", validate_input)
    graph.add_edge(START, "validate_input")
    previous = "validate_input"
    for step in definition.steps:
        if step.for_each:
            fan = FanOut(step, execute)
            graph.add_node(fan.worker, fan.run_item, input_schema=Work)
            graph.add_node(fan.join, fan.collect)
            graph.add_conditional_edges(previous, fan.dispatch, [fan.worker, fan.join])
            graph.add_edge(fan.worker, fan.join)
            previous = fan.join
        else:
            name = f"step-{step.id}"
            graph.add_node(name, Single(step, execute).run)
            graph.add_edge(previous, name)
            previous = name
    graph.add_node("validate_output", validate_output)
    graph.add_edge(previous, "validate_output")
    graph.add_edge("validate_output", END)
    return graph.compile(checkpointer=checkpointer)
