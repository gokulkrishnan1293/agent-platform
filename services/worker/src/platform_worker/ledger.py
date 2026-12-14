"""Persist trace and usage in short transactions, never across model calls."""

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Job, Run
from platform_db.repositories.jobs import owned
from platform_db.repositories.runs import append
from platform_worker.episode import maybe_write_episode
from platform_worker.run_items import write_items
from platform_worker.settle import settle_children


class BudgetExceeded(Exception):
    pass


def emit(engine, work, store, kind, data, step, index, parent):
    with Session(engine) as db, db.begin():
        owned(db, work)
        run = db.get_one(Run, work.run_id)
        usage = dict(run.usage)
        if kind in ("tool_call", "model_call"):
            usage[kind + "s"] += 1
            for key in ("tokens_in", "tokens_out", "cost_usd"):
                if data.get(key) is not None:
                    usage[key] = usage.get(key, 0) + data[key]
            run.usage = usage
        event = append(db, run, kind, data, step, index, parent, store)
        limit = work.definition.get("limits", {}).get("max_tokens")
    if limit and usage["tokens_in"] + usage["tokens_out"] > limit:
        raise BudgetExceeded("Run token budget exceeded")
    return event


def finish(engine, work, output=None, error=None, retry=False, citations=None):
    with Session(engine) as db, db.begin():
        job = owned(db, work, check_cancel=False)
        run = db.get_one(Run, work.run_id)
        now = datetime.now(UTC)
        job.locked_by = job.locked_until = None
        if job.payload.get("cancel"):
            run.status = "cancelled"
        elif error:
            job.last_error = error["message"]
            if error.get("step_id") == "validate_output":
                append(db, run, "validation", dict(passed=False, errors=[error["message"]]))
            append(db, run, "error", error, error.get("step_id"))
            if retry and job.attempts < job.max_attempts:
                job.status = "queued"
                job.run_after = now + timedelta(seconds=2**job.attempts)
                return
            run.status, run.error = "failed", error
        else:
            run.status, run.output = "succeeded", output
            if run.agent_id:
                write_items(db, run, work.definition, citations or {})
            append(db, run, "validation", {"passed": True})
        if run.mode == "eval":
            db.add(Job(id=new_id(IdPrefix.JOB), kind="eval", payload={"run_id": run.id}))
        if run.agent_id is None:
            settle_children(db, run)
        job.status = "failed" if run.status == "failed" else "succeeded"
        run.ended_at = now
        duration = int((now - run.started_at).total_seconds() * 1000)
        run.usage = {**(run.usage or {}), "duration_ms": duration}
        if run.status == "succeeded" and run.agent_id:
            maybe_write_episode(db, run, work.definition)
        append(db, run, "run_finished", dict(status=run.status, usage=run.usage))
