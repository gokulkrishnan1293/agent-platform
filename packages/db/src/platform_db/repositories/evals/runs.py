"""Eval runs: one run in mode `eval` per case, released `concurrency` at a time."""

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import EvalCase, EvalResult, EvalRun, Job, Run


def release_next(db: Session, eval_run: EvalRun, count: int = 1) -> None:
    """Queue the run job of the next `count` cases still waiting for a slot."""
    waiting = db.scalars(
        select(EvalResult)
        .where(EvalResult.eval_run_id == eval_run.id, EvalResult.released_at.is_(None))
        .order_by(EvalResult.eval_case_id)
        .limit(count)
    )
    for result in waiting:
        result.released_at = datetime.now(UTC)
        payload = {"run_id": result.run_id, "skills": eval_run.skills}
        db.add(Job(id=new_id(IdPrefix.JOB), kind="run", payload=payload))
    db.flush()


def start_eval_run(
    db: Session, eval_run: EvalRun, cases: list[EvalCase], run_fields: dict[str, Any]
) -> EvalRun:
    """`run_fields` are what every case run shares: agent, version or snapshot, hash, user."""
    db.add(eval_run)
    db.flush()
    for case in cases:
        run = Run(id=new_id(IdPrefix.RUN), mode="eval", status="queued", input=case.input, **run_fields)
        db.add(run)
        db.flush()
        db.add(
            EvalResult(
                eval_run_id=eval_run.id, eval_case_id=case.id, case_revision=case.revision, run_id=run.id
            )
        )
    db.flush()
    release_next(db, eval_run, eval_run.concurrency)
    return eval_run


def eval_runs_of_set(db: Session, eval_set_id: str, limit: int = 50) -> list[EvalRun]:
    query = select(EvalRun).where(EvalRun.eval_set_id == eval_set_id)
    return list(db.scalars(query.order_by(EvalRun.created_at.desc(), EvalRun.id.desc()).limit(limit)))


def results_of(db: Session, eval_run_id: str) -> list[tuple[EvalResult, Run, EvalCase]]:
    query = (
        select(EvalResult, Run, EvalCase)
        .join(Run, Run.id == EvalResult.run_id)
        .join(
            EvalCase,
            (EvalCase.id == EvalResult.eval_case_id) & (EvalCase.revision == EvalResult.case_revision),
        )
        .where(EvalResult.eval_run_id == eval_run_id)
        .order_by(EvalResult.eval_case_id)
    )
    return [(r, run, case) for r, run, case in db.execute(query)]


def newest_succeeded(
    db: Session, eval_set_id: str, *, definition_hash: str | None = None, agent_version_id: str | None = None
) -> EvalRun | None:
    query = select(EvalRun).where(EvalRun.eval_set_id == eval_set_id, EvalRun.status == "succeeded")
    if definition_hash is not None:
        query = query.where(EvalRun.definition_hash == definition_hash, EvalRun.memory_mode == "off")
    if agent_version_id is not None:
        query = query.where(EvalRun.agent_version_id == agent_version_id, EvalRun.memory_mode == "off")
    return db.scalar(query.order_by(EvalRun.created_at.desc(), EvalRun.id.desc()).limit(1))
