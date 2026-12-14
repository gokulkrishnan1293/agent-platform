import asyncio
import logging
from datetime import UTC, datetime
from functools import partial

from jsonschema import ValidationError
from sqlalchemy.orm import Session

import platform_tools
from platform_core.definitions.agents import AgentDefinition
from platform_core.registry import Deadline, ToolContext
from platform_core.runtime import Runner, StepFailure, build_graph
from platform_db.repositories.jobs import Cancelled, LostLease, claim, owned, renew
from platform_worker.ledger import BudgetExceeded, emit, finish
from platform_worker.recall import make_recall

log = logging.getLogger(__name__)


async def execute(engine, work, saver, settings, tokens, store):
    definition = AgentDefinition.model_validate(work.definition)
    elapsed = (datetime.now(UTC) - work.started_at).total_seconds()
    timeout = definition.limits.timeout_s if definition.limits else None
    remaining = timeout - elapsed if timeout else None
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


async def supervise(engine, work, *args):
    with Session(engine) as db:
        owned(db, work)
    if work.exhausted:
        raise StepFailure("attempts_exhausted", "Worker lease expired on final attempt")
    task = asyncio.create_task(execute(engine, work, *args))
    try:
        while not task.done():
            await asyncio.wait([task], timeout=5)
            if not task.done():
                with Session(engine) as db, db.begin():
                    renew(db, work)
        return await task
    finally:
        if not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


async def process_one(engine, saver, settings, tokens, store):
    with Session(engine) as db, db.begin():
        work = claim(db)
    if not work:
        return False
    try:
        output = await supervise(engine, work, saver, settings, tokens, store)
    except LostLease:
        log.warning("Lost lease on %s", work.id)
    except Cancelled:
        finish(engine, work)
    except StepFailure as exc:
        error = {"code": exc.code, "message": str(exc)}
        if exc.step_id:
            error["step_id"] = exc.step_id
        finish(engine, work, error=error)
    except ValidationError as exc:
        finish(
            engine,
            work,
            error={"code": "invalid_output", "message": exc.message, "step_id": "validate_output"},
        )
    except (BudgetExceeded, TimeoutError) as exc:
        finish(engine, work, error={"code": "limit_exceeded", "message": str(exc) or "Run timed out"})
    except Exception as exc:
        log.exception("Run %s interrupted", work.run_id)
        finish(engine, work, error={"code": "interrupted", "message": type(exc).__name__}, retry=True)
    else:
        finish(engine, work, output=output[0], citations=output[1])
    return True
