"""An attempt-specific lease fences writes from displaced workers."""

from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_db.models import Job

LEASE = timedelta(seconds=30)


class LostLease(Exception):
    pass


class Cancelled(Exception):
    pass


def owned(db: Session, work, *, check_cancel: bool = True) -> Job:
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


def renew(db: Session, work) -> None:
    job = owned(db, work)
    job.locked_until = func.clock_timestamp() + LEASE
