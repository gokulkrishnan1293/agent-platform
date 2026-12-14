"""Scheduled upkeep (`maintenance` jobs): episodes past their feedback window, memory past `expires_at`."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Episode, Job, Memory

EVERY = timedelta(minutes=15)


def mark_unreviewed(db: Session) -> int:
    """No feedback by `review_due_at`: still a precedent, never a confirmation (docs/06-memory.md)."""
    query = select(Episode).where(
        Episode.review_status == "awaiting_feedback", Episode.review_due_at <= func.now()
    )
    episodes = list(db.scalars(query.with_for_update(skip_locked=True)))
    for episode in episodes:
        episode.review_status = "unreviewed"
        memory = db.get_one(Memory, episode.memory_id)
        memory.body = (memory.body or {}) | {"review_status": "unreviewed"}
        memory.updated_at = datetime.now(UTC)
    return len(episodes)


def expire_memory(db: Session) -> int:
    query = (
        update(Memory)
        .where(Memory.expires_at <= func.now(), Memory.status.in_(["active", "candidate"]))
        .values(status="expired", updated_at=func.now())
    )
    return db.execute(query).rowcount  # type: ignore[attr-defined, no-any-return]


TASKS: dict[str, Callable[[Session], int]] = {
    "mark_unreviewed": mark_unreviewed,
    "expire_memory": expire_memory,
}


def schedule(db: Session, task: str, after: timedelta = timedelta(0)) -> bool:
    """Queues the task unless it is already queued or running; True when a job was added."""
    db.execute(select(func.pg_advisory_xact_lock(func.hashtext(f"maintenance/{task}"))))
    pending = select(Job.id).where(
        Job.kind == "maintenance",
        Job.payload["task"].astext == task,
        Job.status.in_(["queued", "running"]),
    )
    if db.scalar(pending.limit(1)) is not None:
        return False
    run_after = datetime.now(UTC) + after
    db.add(Job(id=new_id(IdPrefix.JOB), kind="maintenance", payload={"task": task}, run_after=run_after))
    return True
