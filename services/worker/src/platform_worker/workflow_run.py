"""Runs one claimed workflow run: tool steps in place, agent steps as child runs in this worker."""

import asyncio
from functools import partial

import platform_tools
from platform_core.definitions.applications import ApplicationDefinition
from platform_core.registry import Deadline, ToolContext
from platform_core.runtime import WorkflowRunner, build_workflow_graph
from platform_worker.agent_run import remaining_time
from platform_worker.children import start_child
from platform_worker.ledger import emit


async def execute_workflow(engine, work, saver, settings, tokens, store, *, run_child):
    definition = ApplicationDefinition.model_validate(work.definition)
    remaining = remaining_time(work, definition.limits.timeout_s if definition.limits else None)
    context = ToolContext(
        work.run_id, store, Deadline.after(remaining if remaining is not None else float("inf"))
    )
    child = partial(run_child, saver=saver, settings=settings, tokens=tokens, store=store)

    async def start(step, args, index):
        return await start_child(engine, work, step, args, index, child)

    runner = WorkflowRunner(platform_tools.load(), context, partial(emit, engine, work, store), start)
    graph = build_workflow_graph(definition, runner.execute, saver)
    config = {"configurable": {"thread_id": work.run_id}, "recursion_limit": 20 + 4 * len(definition.steps)}
    async with asyncio.timeout(remaining):
        state = await graph.aget_state(config)
        if state.values and not state.next and "output" in state.values:
            return state.values["output"], {}
        initial = None if state.next else {"input": work.inputs}
        result = await graph.ainvoke(initial, config, durability="sync")
        for detail in result.get("errors", []):
            if detail["code"] == "bad_reference":
                runner.emit("error", detail, detail["step_id"], detail["item_index"], None)
        return result["output"], {}
