"""Claiming and settling background jobs other than runs (feedback, promotion): lease, retry, finish."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from platform_db.models import Job

LEASE = timedelta(seconds=120)


@dataclass(frozen=True)
class Lease:
    job_id: str
    owner: str
    attempts: int
    max_attempts: int
    payload: dict[str, Any]


def claim_kind(db: Session, kind: str) -> Lease | None:
    now = func.clock_timestamp()
    due = or_(
        and_(Job.status == "queued", Job.run_after <= now),
        and_(Job.status == "running", Job.locked_until <= now),
    )
    query = select(Job).where(Job.kind == kind, due).order_by(Job.run_after, Job.created_at)
    job = db.scalar(query.limit(1).with_for_update(skip_locked=True))
    if not job:
        return None
    job.status, job.locked_by, job.locked_until = "running", uuid4().hex, now + LEASE
    job.attempts += 1
    db.flush()
    return Lease(job.id, job.locked_by, job.attempts, job.max_attempts, dict(job.payload))


def held(db: Session, lease: Lease) -> Job | None:
    job = db.get(Job, lease.job_id, with_for_update=True)
    return job if job and job.status == "running" and job.locked_by == lease.owner else None


def settle(db: Session, lease: Lease, error: str | None = None) -> bool:
    """Finish the job, or on error back off and requeue; False when the job failed for good."""
    job = held(db, lease)
    if not job:
        return True
    job.locked_by = job.locked_until = None
    if error is None:
        job.status = "succeeded"
        return True
    job.last_error = error
    if lease.attempts < lease.max_attempts:
        job.status, job.run_after = "queued", datetime.now(UTC) + timedelta(seconds=2**lease.attempts)
        return True
    job.status = "failed"
    return False
