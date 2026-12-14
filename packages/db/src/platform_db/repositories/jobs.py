"""Run queue. An attempt-specific lease fences writes from displaced workers."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from platform_db.models import AgentVersion, Job, Run
from platform_db.repositories.runs import append

LEASE = timedelta(seconds=30)


class LostLease(Exception):
    pass


class Cancelled(Exception):
    pass


@dataclass
class Claim:
    id: str
    owner: str
    run_id: str
    definition: dict
    skills: dict
    inputs: dict
    started_at: datetime
    exhausted: bool
    mode: str = "playground"
    memory_mode: str = "off"


def claim(db: Session) -> Claim | None:
    now = func.clock_timestamp()
    query = (
        select(Job)
        .where(
            Job.kind == "run",
            or_(
                and_(Job.status == "queued", Job.run_after <= now),
                and_(Job.status == "running", Job.locked_until <= now),
            ),
        )
        .order_by(Job.run_after, Job.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    job = db.scalar(query)
    if not job:
        return None
    run = db.get_one(Run, job.payload["run_id"])
    exhausted = job.attempts >= job.max_attempts
    job.status = "running"
    job.locked_by = uuid4().hex
    job.locked_until = now + LEASE
    if not exhausted:
        job.attempts += 1
    if run.status == "queued":
        run.usage = dict(tokens_in=0, tokens_out=0, tool_calls=0, model_calls=0)
        run.status = "running"
        run.started_at = now
        append(db, run, "run_started", {"status": "running"})
    db.flush()
    definition = run.definition_snapshot or db.get_one(AgentVersion, run.agent_version_id).definition
    return Claim(
        job.id,
        job.locked_by,
        run.id,
        definition,
        job.payload["skills"],
        run.input,
        run.started_at,
        exhausted,
        run.mode,
        run.memory_mode,
    )


def owned(db: Session, work: Claim, *, check_cancel: bool = True) -> Job:
    job = db.scalar(
        select(Job)
        .where(
            Job.id == work.id,
            Job.status == "running",
            Job.locked_by == work.owner,
            Job.locked_until > func.clock_timestamp(),
        )
        .with_for_update()
    )
    if not job:
        raise LostLease()
    if check_cancel and job.payload.get("cancel"):
        raise Cancelled()
    return job


def renew(db: Session, work: Claim) -> None:
    job = owned(db, work)
    job.locked_until = func.clock_timestamp() + LEASE
