"""A workflow run's bookkeeping when it ends: children's usage added in, unfinished children cancelled."""

from datetime import UTC, datetime

from sqlalchemy import select

from platform_db.models import Job, Run
from platform_db.repositories.runs import append

SUMMED = ("tokens_in", "tokens_out", "tool_calls", "model_calls", "cost_usd")


def settle_children(db, run) -> None:
    usage = dict(run.usage or {})
    for child in db.scalars(select(Run).where(Run.parent_run_id == run.id)):
        for key in SUMMED:
            if (child.usage or {}).get(key) is not None:
                usage[key] = usage.get(key, 0) + child.usage[key]
        if child.status in ("queued", "running"):
            child.status, child.ended_at = "cancelled", datetime.now(UTC)
            append(db, child, "run_finished", dict(status="cancelled", usage=child.usage))
            for job in db.scalars(select(Job).where(Job.payload["run_id"].astext == child.id)):
                job.status, job.locked_by, job.locked_until = "failed", None, None
    run.usage = usage
