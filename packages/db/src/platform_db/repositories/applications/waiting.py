"""Where an application's feedback lands, and the cases still waiting for it."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Episode, Memory, Run


def feedback_target(
    db: Session, application_id: str, agent_id: str, case_key: str, run_id: str | None
) -> Run | None:
    """The named run, or the latest succeeded run of this agent in this application for the case key."""
    query = select(Run).where(
        Run.application_id == application_id,
        Run.agent_id == agent_id,
        Run.case_key == case_key,
        Run.status == "succeeded",
    )
    if run_id is not None:
        return db.scalar(query.where(Run.id == run_id))
    return db.scalar(query.order_by(Run.ended_at.desc(), Run.id.desc()).limit(1))


def awaiting_feedback(db: Session, application_id: str, limit: int = 100) -> list[dict[str, Any]]:
    """Episodes of this application's runs still awaiting feedback, oldest first."""
    query = (
        select(Episode, Memory.agent_id, Run.ended_at)
        .join(Memory, Memory.id == Episode.memory_id)
        .join(Run, Run.id == Episode.run_id)
        .where(Memory.application_id == application_id, Episode.review_status == "awaiting_feedback")
        .order_by(Run.ended_at, Episode.memory_id)
        .limit(limit)
    )
    return [
        dict(
            run_id=episode.run_id,
            agent_id=agent_id,
            case_key=episode.case_key,
            ended_at=ended_at,
            review_due_at=episode.review_due_at,
        )
        for episode, agent_id, ended_at in db.execute(query)
    ]
