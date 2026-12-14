import asyncio

import pytest
from sqlalchemy import Engine, inspect

from platform_core.definitions.agents import AgentDefinition
from platform_core.runtime import build_graph
from platform_db.checkpoints import checkpoints


@pytest.mark.db
def test_new_connection_resumes_without_repeating_completed_work(scratch_engine: Engine) -> None:
    definition = AgentDefinition.model_validate(
        {
            "name": "resume",
            "version": "draft",
            "model": {},
            "input_schema": {},
            "output_schema": {},
            "steps": [
                {"id": name, "type": "tool", "tool": {"name": name, "version": "1.0.0"}, **params}
                for name, params in [
                    ("prepare", {}),
                    ("read", {"for_each": "$steps.prepare", "inputs": {"page": "$item"}}),
                ]
            ],
        }
    )
    calls = []

    async def execute(step, args, index):
        calls.append((step.id, index))
        if step.id == "prepare":
            return [1, 2]
        if index == 1 and calls.count(("read", 1)) == 1:
            await asyncio.sleep(0.05)
            raise ConnectionError("interrupted")
        return args["page"]

    async def run():
        config = {"configurable": {"thread_id": "run_resume"}}
        async with checkpoints(scratch_engine) as saver:
            graph = build_graph(definition, execute, saver)
            with pytest.raises(ConnectionError):
                await graph.ainvoke({"input": {}}, config, durability="sync")
        async with checkpoints(scratch_engine) as saver:
            resumed = build_graph(definition, execute, saver)
            return await resumed.ainvoke(None, config)

    assert asyncio.run(run())["output"] == [1, 2]
    assert calls.count(("prepare", None)) == calls.count(("read", 0)) == 1
    assert calls.count(("read", 1)) == 2
    assert inspect(scratch_engine).has_table("checkpoints", schema="checkpoints")
    assert not inspect(scratch_engine).has_table("checkpoints", schema="public")
