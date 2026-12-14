"""Summarising an eval run from its scored results."""

from typing import Any

from sqlalchemy.orm import Session

from platform_core.evaluation import CaseOutcome, summarize
from platform_db.repositories.evals.runs import results_of


def summary_of(db: Session, eval_run_id: str) -> dict[str, Any]:
    outcomes = [
        CaseOutcome(
            result.metrics or {},
            result.score or 0.0,
            bool(result.passed),
            run.status == "succeeded",
            run.usage,
        )
        for result, run, _ in results_of(db, eval_run_id)
    ]
    return summarize(outcomes)
