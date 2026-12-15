"""A step offered memory tools: the preamble section, citations without preloaded memory, `receive_memory`."""

from platform_core.definitions.agents import AgentStep, RecallTool, RememberTool, item_collections
from platform_core.runtime.context import step_context
from platform_core.runtime.memory_tools import MemoryAccess

OUTPUT = {
    "type": "object",
    "properties": {"findings": {"type": "array", "items": {"type": "object", "properties": {}}}},
    "x-item-collections": {"findings": {"path": "findings"}},
}


async def find(query, kinds, skip):
    return []


def _step(receive: bool = True) -> AgentStep:
    data = dict(id="s", type="agent", skill={"name": "k", "version": 1}, output_schema=OUTPUT)
    return AgentStep.model_validate(data | {"receive_memory": receive})


def _access(search) -> MemoryAccess:
    return MemoryAccess("playground/a", search, None, RecallTool(enabled=True), RememberTool())


def test_recall_alone_offers_citations_and_explains_the_tool():
    start = step_context(_step(), {}, "skill", [], item_collections(OUTPUT), _access(find))
    assert start.memory is not None and start.memory.handles("recall_memory")
    assert "## Memory tools" in start.memory_text and "recall_memory" in start.memory_text
    assert "with remember" not in start.memory_text
    items = start.submit_schema["properties"]["findings"]["items"]["properties"]
    assert "memory_used" in items


def test_steps_that_do_not_receive_memory_get_no_tools():
    start = step_context(_step(receive=False), {}, "skill", [], item_collections(OUTPUT), _access(find))
    assert start.memory is None and start.memory_text == ""
    assert "memory_used" not in start.submit_schema["properties"]["findings"]["items"]["properties"]


def test_no_tool_offered_means_no_session():
    start = step_context(_step(), {}, "skill", [], item_collections(OUTPUT), _access(None))
    assert start.memory is None
