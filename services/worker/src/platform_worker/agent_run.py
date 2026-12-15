"""Runs one claimed agent run: compile its definition and invoke (or resume) the graph."""

import asyncio
from datetime import UTC, datetime
from functools import partial

import platform_tools
from platform_core.definitions.agents import AgentDefinition
from platform_core.registry import Deadline, ToolContext
from platform_core.runtime import Runner, build_graph
from platform_worker.deltas import make_publish
from platform_worker.ledger import emit
from platform_worker.memory_tools import make_memory_access
from platform_worker.recall import make_recall


def remaining_time(work, timeout: int | None) -> float | None:
    elapsed = (datetime.now(UTC) - work.started_at).total_seconds()
    return timeout - elapsed if timeout else None


async def execute(engine, work, saver, settings, tokens, store):
    definition = AgentDefinition.model_validate(work.definition)
    remaining = remaining_time(work, definition.limits.timeout_s if definition.limits else None)
    context = ToolContext(
        work.run_id, store, Deadline.after(remaining if remaining is not None else float("inf"))
    )
    runner = Runner(
        definition,
        work.skills,
        platform_tools.load(),
        context,
        settings,
        tokens,
        partial(emit, engine, work, store),
        memory_access=make_memory_access(engine, work, definition),
        publish=make_publish(engine, work),
    )
    graph = build_graph(definition, runner.execute, saver, make_recall(engine, work, definition, runner))
    config = {"configurable": {"thread_id": work.run_id}, "recursion_limit": 10 + 3 * len(definition.steps)}
    async with asyncio.timeout(remaining):
        state = await graph.aget_state(config)
        runner.memory = state.values.get("memory", []) if state.values else []
        if state.values and not state.next and "output" in state.values:
            return state.values["output"], state.values.get("citations", {})
        initial = None if state.next else {"input": work.inputs}
        result = await graph.ainvoke(initial, config, durability="sync")
        for detail in result.get("errors", []):
            if detail["code"] == "bad_reference":
                runner.emit("error", detail, detail["step_id"], detail["item_index"], None)
        return result["output"], result.get("citations", {})
