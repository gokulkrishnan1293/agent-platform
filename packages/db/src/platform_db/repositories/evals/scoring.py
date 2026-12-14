"""The `eval` job: score one finished case run, then release the next case or finish the eval run."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from platform_db.models import AgentVersion, EvalCase, EvalResult, EvalRun, EvalSet, Job, Run
from platform_db.repositories.evals.runs import release_next
from platform_db.repositories.evals.summary import summary_of

LEASE = timedelta(seconds=120)


@dataclass(frozen=True)
class ScoreWork:
    job_id: str
    owner: str
    attempts: int
    max_attempts: int
    eval_run_id: str
    eval_case_id: str
    expected: dict[str, Any]
    actual: dict[str, Any] | None
    """None when the case run did not succeed."""
    scoring: dict[str, Any]
    definition: dict[str, Any]


def claim_score(db: Session) -> ScoreWork | None:
    now = func.clock_timestamp()
    due = or_(
        and_(Job.status == "queued", Job.run_after <= now),
        and_(Job.status == "running", Job.locked_until <= now),
    )
    query = select(Job).where(Job.kind == "eval", due).order_by(Job.run_after, Job.created_at)
    job = db.scalar(query.limit(1).with_for_update(skip_locked=True))
    if not job:
        return None
    job.status, job.locked_by, job.locked_until = "running", uuid4().hex, now + LEASE
    job.attempts += 1
    result = db.scalars(select(EvalResult).where(EvalResult.run_id == job.payload["run_id"])).one()
    run = db.get_one(Run, result.run_id)
    case = db.get_one(EvalCase, (result.eval_case_id, result.case_revision))
    eval_run = db.get_one(EvalRun, result.eval_run_id)
    eval_set = db.get_one(EvalSet, eval_run.eval_set_id)
    definition = run.definition_snapshot or db.get_one(AgentVersion, run.agent_version_id).definition
    db.flush()
    return ScoreWork(
        job.id,
        job.locked_by,
        job.attempts,
        job.max_attempts,
        eval_run.id,
        result.eval_case_id,
        case.expected,
        run.output if run.status == "succeeded" else None,
        eval_set.scoring,
        definition,
    )


def _owned(db: Session, work: ScoreWork) -> Job | None:
    job = db.get(Job, work.job_id, with_for_update=True)
    return job if job and job.status == "running" and job.locked_by == work.owner else None


def record_score(
    db: Session, work: ScoreWork, metrics: dict[str, float], score: float, diff: list[Any], passed: bool
) -> None:
    job = _owned(db, work)
    if not job:
        return
    eval_run = db.get_one(EvalRun, work.eval_run_id, with_for_update=True)
    result = db.get_one(EvalResult, (work.eval_run_id, work.eval_case_id))
    if result.scored_at is None:
        result.metrics, result.score, result.diff, result.passed = metrics, score, diff, passed
        result.scored_at = datetime.now(UTC)
        release_next(db, eval_run)
    job.status, job.locked_by, job.locked_until = "succeeded", None, None
    db.flush()
    pending = db.scalar(
        select(func.count())
        .select_from(EvalResult)
        .where(EvalResult.eval_run_id == eval_run.id, EvalResult.scored_at.is_(None))
    )
    if not pending and eval_run.status == "running":
        eval_run.summary = summary_of(db, eval_run.id)
        eval_run.status, eval_run.ended_at = "succeeded", datetime.now(UTC)


def retry_score(db: Session, work: ScoreWork, error: str) -> bool:
    """Back off and requeue; False when attempts are used up and the case should be scored as failed."""
    job = _owned(db, work)
    if not job or work.attempts >= work.max_attempts:
        return False
    job.status, job.locked_by, job.locked_until, job.last_error = "queued", None, None, error
    job.run_after = datetime.now(UTC) + timedelta(seconds=2**work.attempts)
    return True
