"""The memory tools in one step: what is offered, caps, argument checks, skipped ids and events."""

import asyncio
from typing import Any

from platform_core.definitions.agents import RecallTool, RememberTool
from platform_core.runtime.memory_tools import MemoryAccess, MemorySession
from platform_core.runtime.trace import Trace


def _access(search=True, save=True, **caps: Any) -> tuple[MemoryAccess, list]:
    calls: list = []

    async def find(query, kinds, skip):
        calls.append(("search", query, kinds, list(skip)))
        return [
            dict(id=f"mem_{i}", kind="lesson", text="t", status="active", case_count=1, score=0.5)
            for i in range(9)
        ]

    async def keep(text, kind, same_as, step):
        calls.append(("save", text, kind, same_as, step))
        return dict(result="saved", memory_id="mem_new", kind=kind)

    recall = RecallTool(enabled=search, **{k: v for k, v in caps.items() if k in RecallTool.model_fields})
    remember = RememberTool(enabled=save, **{k: v for k, v in caps.items() if k in RememberTool.model_fields})
    access = MemoryAccess("playground/a", find if search else None, keep if save else None, recall, remember)
    return access, calls


def _trace() -> tuple[Trace, list]:
    events: list = []
    return Trace(lambda kind, data, *rest: events.append((kind, data)) or "evt", "classify", None), events


def test_only_the_offered_tools_are_specified_and_handled():
    access, _ = _access(save=False)
    session = MemorySession(access, [])
    assert [s["function"]["name"] for s in session.specs()] == ["recall_memory"]
    assert session.handles("recall_memory") and not session.handles("remember")


def test_recall_skips_given_ids_caps_items_and_calls_and_logs_the_query():
    access, calls = _access(max_calls=1, max_items=2)
    session, (trace, events) = MemorySession(access, ["mem_pre"]), _trace()
    result = asyncio.run(session.call("recall_memory", {"query": "page map"}, trace))
    assert [i["id"] for i in result["items"]] == ["mem_0", "mem_1"] and "score" not in result["items"][0]
    assert calls[0] == ("search", "page map", ["lesson", "fact", "correction"], ["mem_pre"])
    kind, data = events[0]
    assert kind == "memory_read" and data["query"] == "page map" and data["source"] == "recall_memory"
    assert session.given == ["mem_pre", "mem_0", "mem_1"]
    assert "limit reached" in asyncio.run(session.call("recall_memory", {"query": "x"}, trace))["error"]


def test_remember_checks_arguments_passes_the_step_and_rejects_over_its_cap():
    access, calls = _access(max_writes=1)
    session, (trace, events) = MemorySession(access, []), _trace()
    assert "error" in asyncio.run(session.call("remember", {"text": "x", "kind": "episode"}, trace))
    done = asyncio.run(session.call("remember", {"text": "Use the map.", "kind": "lesson"}, trace))
    assert done == {"result": "saved", "memory_id": "mem_new"}
    assert calls == [("save", "Use the map.", "lesson", None, "classify")]
    over = asyncio.run(session.call("remember", {"text": "Again.", "kind": "fact"}, trace))
    assert over == {"result": "rejected", "reason": "limit_reached"}
    assert [(k, d["result"]) for k, d in events] == [("memory_write", "saved"), ("memory_write", "rejected")]
