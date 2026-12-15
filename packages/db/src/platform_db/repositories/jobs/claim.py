"""Run claims. A workflow run's child jobs are claimed only by the worker running the workflow."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from platform_db.models import AgentVersion, ApplicationVersion, Job, Run
from platform_db.repositories.jobs.lease import LEASE
from platform_db.repositories.runs import append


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
    workflow: bool = False
    children: dict[str, Any] = field(default_factory=dict)
    """Workflow runs: each agent step's snapshot (agent, version, definition hash, skills)."""
    parent_run_id: str | None = None


def claim(db: Session) -> Claim | None:
    """The next run job that is not a child run's: queued and due, or running with an expired lease."""
    now = func.clock_timestamp()
    query = (
        select(Job)
        .where(
            Job.kind == "run",
            ~Job.payload.has_key("parent"),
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
    return _take(db, job) if job else None


def claim_job(db: Session, job_id: str) -> Claim | None:
    """A child run's job, by id; None while another worker holds a live lease on it."""
    now = func.clock_timestamp()
    job = db.scalar(
        select(Job)
        .where(
            Job.id == job_id,
            or_(Job.status == "queued", and_(Job.status == "running", Job.locked_until <= now)),
        )
        .with_for_update(skip_locked=True)
    )
    return _take(db, job) if job else None


def _take(db: Session, job: Job) -> Claim:
    now = func.clock_timestamp()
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
    workflow = run.agent_id is None
    if workflow:
        definition = db.get_one(ApplicationVersion, run.application_version_id).definition
    else:
        definition = run.definition_snapshot or db.get_one(AgentVersion, run.agent_version_id).definition
    return Claim(
        job.id,
        job.locked_by or "",
        run.id,
        definition,
        job.payload.get("skills", {}),
        run.input,
        run.started_at,
        exhausted,
        run.mode,
        run.memory_mode,
        workflow,
        job.payload.get("children", {}),
        run.parent_run_id,
    )
