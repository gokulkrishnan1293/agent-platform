"""Receiving feedback: a new revision for a run, and the job that processes it."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Feedback, Job, Run


def submit(
    db: Session, run: Run, final: dict, user: str, *, source: str = "playground", partial: bool = False
) -> Feedback:
    """Playground feedback numbers its own revisions: each correction of a run is the next one."""
    db.get(Run, run.id, with_for_update=True)
    latest = db.scalar(select(func.max(Feedback.revision)).where(Feedback.run_id == run.id)) or 0
    feedback = Feedback(
        id=new_id(IdPrefix.FEEDBACK),
        application_id=run.application_id,
        agent_id=run.agent_id,
        case_key=run.case_key,
        run_id=run.id,
        revision=latest + 1,
        final_answer=final,
        source=source,
        partial=partial,
        created_by=user,
    )
    db.add(feedback)
    db.flush()
    db.add(Job(id=new_id(IdPrefix.JOB), kind="feedback", payload={"feedback_id": feedback.id}))
    return feedback
