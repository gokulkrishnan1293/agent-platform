import asyncio

from platform_core.definitions.agents import AgentDefinition
from platform_core.runtime import build_graph

OUTPUT = {
    "type": "object",
    "properties": {"findings": {"type": "array", "items": {"type": "object", "additionalProperties": False}}},
    "x-item-collections": {"findings": {"path": "findings"}},
}


def agent():
    step = {"id": "only", "type": "tool", "tool": {"name": "echo", "version": "1.0.0"}}
    return AgentDefinition.model_validate(
        dict(name="t", version="draft", model={}, input_schema={}, output_schema=OUTPUT, steps=[step])
    )


async def cite(step, args, index):
    return {"findings": [{"memory_used": ["mem_1"]}, {}]}


def test_load_memory_then_citations_leave_the_output():
    seen = []

    async def recall(value):
        seen.append(value)
        return [{"id": "mem_1", "kind": "lesson", "text": "t"}]

    result = asyncio.run(build_graph(agent(), cite, recall=recall).ainvoke({"input": {"a": 1}}))
    assert seen == [{"a": 1}] and result["memory"][0]["id"] == "mem_1"
    assert result["output"] == {"findings": [{}, {}]}
    assert result["citations"] == {"findings": [["mem_1"], []]}


def test_memory_off_loads_nothing():
    result = asyncio.run(build_graph(agent(), cite).ainvoke({"input": {}}))
    assert result["memory"] == []
