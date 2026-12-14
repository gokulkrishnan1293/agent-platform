"""The evaluation aggregate: eval sets, revisioned cases, eval runs and their scored results."""

from platform_db.repositories.evals.cases import (
    NewCase,
    add_cases,
    archive_case,
    latest_case,
    latest_cases,
    revise_case,
)
from platform_db.repositories.evals.runs import (
    eval_runs_of_set,
    newest_succeeded,
    release_next,
    results_of,
    start_eval_run,
)
from platform_db.repositories.evals.scoring import ScoreWork, claim_score, record_score, retry_score
from platform_db.repositories.evals.sets import create_set, eval_set_named, eval_sets

__all__ = [
    "NewCase",
    "ScoreWork",
    "add_cases",
    "archive_case",
    "claim_score",
    "create_set",
    "eval_runs_of_set",
    "eval_set_named",
    "eval_sets",
    "latest_case",
    "latest_cases",
    "newest_succeeded",
    "record_score",
    "release_next",
    "results_of",
    "retry_score",
    "revise_case",
    "start_eval_run",
]
