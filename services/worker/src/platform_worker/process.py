"""Claim a run and execute it under a renewed lease; every outcome ends in `finish`."""

import asyncio
import logging
from functools import partial

from jsonschema import ValidationError
from sqlalchemy.orm import Session

from platform_core.runtime import StepFailure
from platform_db.repositories.jobs import Cancelled, LostLease, claim, owned, renew
from platform_worker.agent_run import execute
from platform_worker.ledger import BudgetExceeded, finish
from platform_worker.workflow_run import execute_workflow

log = logging.getLogger(__name__)


async def supervise(engine, work, *args):
    with Session(engine) as db:
        owned(db, work)
    if work.exhausted:
        raise StepFailure("attempts_exhausted", "Worker lease expired on final attempt")
    run = partial(execute_workflow, run_child=run_claimed) if work.workflow else execute
    task = asyncio.create_task(run(engine, work, *args))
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


async def run_claimed(engine, work, *, saver, settings, tokens, store):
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


async def process_one(engine, saver, settings, tokens, store):
    with Session(engine) as db, db.begin():
        work = claim(db)
    if not work:
        return False
    await run_claimed(engine, work, saver=saver, settings=settings, tokens=tokens, store=store)
    return True
