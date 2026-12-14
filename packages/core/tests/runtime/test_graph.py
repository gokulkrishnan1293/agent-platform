import asyncio

import pytest
from jsonschema import ValidationError

from platform_core.definitions.agents import AgentDefinition
from platform_core.runtime import StepFailure, build_graph


def definition(**overrides):
    step = {"type": "tool", "tool": {"name": "echo", "version": "1.0.0"}}
    return AgentDefinition.model_validate(
        {
            "name": "test",
            "version": "draft",
            "model": {},
            "input_schema": {"required": ["items"]},
            "output_schema": {"type": "array"},
            "steps": [
                {
                    **step,
                    "id": "first",
                    "for_each": "$input.items",
                    "max_concurrency": 2,
                    "inputs": {"value": "$item.value", "n": "$index", "constant": {"literal": True}},
                },
                {**step, "id": "second", "for_each": "$steps.first", "inputs": {"value": "$item"}},
                {**step, "id": "last", "inputs": {"result": "$steps.second"}},
            ],
            "output": "$steps.last.result",
            **overrides,
        }
    )


async def echo(step, args, index):
    if step.id == "last":
        return args
    if step.id == "first":
        assert args["constant"] == {"literal": True} and args["n"] == index
        if args["value"] == "bad":
            raise StepFailure("invalid_input", "bad item")
    return args["value"]


def test_parallel_steps_bound_work_and_preserve_order():
    active = peak = 0

    async def execute(step, args, index):
        nonlocal active, peak
        if step.id == "first":
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.02 if index == 0 else 0)
            active -= 1
        return await echo(step, args, index)

    graph = build_graph(definition(), execute)
    items = [{"value": n} for n in range(5)]
    assert asyncio.run(graph.ainvoke({"input": {"items": items}}))["output"] == list(range(5))
    assert peak == 2


def test_empty_fanout_continues_to_next_step():
    graph = build_graph(definition(), echo)
    assert asyncio.run(graph.ainvoke({"input": {"items": []}}))["output"] == []


def test_skip_keeps_positions_and_records_failures():
    agent = definition()
    agent.steps[0].on_item_error = "skip"
    graph = build_graph(agent, echo)
    items = [{}, {"value": "bad"}, {"value": 3}]
    result = asyncio.run(graph.ainvoke({"input": {"items": items}}))
    assert result["output"] == [None, None, 3]
    assert {e["item_index"]: e["code"] for e in result["errors"]} == {0: "bad_reference", 1: "invalid_input"}


def test_default_item_error_fails_run():
    graph = build_graph(definition(), echo)
    with pytest.raises(StepFailure, match="bad item"):
        asyncio.run(graph.ainvoke({"input": {"items": [{"value": "bad"}]}}))


def test_contract_validation():
    graph = build_graph(definition(output_schema={"type": "object"}), echo)
    with pytest.raises(ValidationError, match="required"):
        asyncio.run(graph.ainvoke({"input": {}}))
    with pytest.raises(ValidationError, match="object"):
        asyncio.run(graph.ainvoke({"input": {"items": []}}))
