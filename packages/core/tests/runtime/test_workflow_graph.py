"""The workflow graph: linear order, parallel steps that really overlap, joins, for_each and the output."""

import asyncio
from typing import Any

import pytest

from platform_core.definitions.applications import ApplicationDefinition
from platform_core.runtime import StepFailure, build_workflow_graph

OBJECT = {"type": "object"}


def agent(step_id: str, **fields: Any) -> dict[str, Any]:
    return {"id": step_id, "type": "agent", "agent": {"name": step_id, "version": "1.0.0"}} | fields


def workflow(steps: list[dict[str, Any]], **fields: Any) -> ApplicationDefinition:
    data = {
        "name": "app",
        "version": "1.0.0",
        "input_schema": OBJECT,
        "output_schema": OBJECT,
        "steps": steps,
    }
    return ApplicationDefinition.model_validate(data | fields)


async def run(definition: ApplicationDefinition, execute: Any, value: dict[str, Any]) -> Any:
    graph = build_workflow_graph(definition, execute)
    return (await graph.ainvoke({"input": value}))["output"]


def test_parallel_steps_overlap_and_a_join_waits_for_both() -> None:
    started = {name: asyncio.Event() for name in ("left", "right")}
    order: list[str] = []

    async def execute(step: Any, args: dict[str, Any], index: int | None) -> Any:
        order.append(step.id)
        if step.id in started:
            started[step.id].set()
            other = "right" if step.id == "left" else "left"
            await asyncio.wait_for(started[other].wait(), timeout=2)  # both must be running at once
        return {"from": step.id, "got": args}

    steps = [
        agent("read", inputs={"doc": "$input.doc"}),
        agent("left", after=["read"], inputs={"text": "$steps.read.got.doc"}),
        agent("right", after=["read"], inputs={"text": "$steps.read.from"}),
        agent(
            "join",
            after=["left", "right"],
            inputs={"a": "$steps.left.got.text", "b": "$steps.right.got.text"},
        ),
    ]
    output = asyncio.run(run(workflow(steps), execute, {"doc": "D"}))
    assert order[0] == "read" and order[-1] == "join"
    assert output == {"from": "join", "got": {"a": "D", "b": "read"}}


def test_for_each_runs_per_element_and_the_output_mapping_joins_steps() -> None:
    async def execute(step: Any, args: dict[str, Any], index: int | None) -> Any:
        if step.id == "page":
            return {"page": args["page"], "index": index}
        return {"pages": [1, 2, 3]}

    steps = [
        agent("split"),
        agent("page", after=["split"], for_each="$steps.split.pages", inputs={"page": "$item"}),
        agent("other", after=["split"]),
    ]
    output = asyncio.run(
        run(workflow(steps, output={"pages": "$steps.page", "n": "$steps.split.pages"}), execute, {})
    )
    assert output["pages"] == [{"page": p, "index": i} for i, p in enumerate([1, 2, 3])]
    assert output["n"] == [1, 2, 3]


def test_a_failed_step_fails_the_run_with_its_step_id() -> None:
    async def execute(step: Any, args: dict[str, Any], index: int | None) -> Any:
        if step.id == "second":
            raise StepFailure("child_failed", "the agent run failed")
        return {}

    with pytest.raises(StepFailure) as failed:
        asyncio.run(run(workflow([agent("first"), agent("second")]), execute, {}))
    assert failed.value.step_id == "second"
