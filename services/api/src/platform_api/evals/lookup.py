"""Finding eval sets, cases and eval runs, with 404s in the API's error shape, and their JSON."""

from typing import Any

from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_db.models import Agent, EvalCase, EvalRun, EvalSet
from platform_db.repositories.evals import latest_case


def find_set(db: Session, eval_set_id: str) -> EvalSet:
    found = db.get(EvalSet, eval_set_id)
    if found is None:
        raise ApiError(404, "eval_set_not_found", f"no eval set {eval_set_id}")
    return found


def find_case(db: Session, case_id: str) -> EvalCase:
    found = latest_case(db, case_id)
    if found is None or found.archived_at is not None:
        raise ApiError(404, "eval_case_not_found", f"no eval case {case_id}")
    return found


def find_eval_run(db: Session, eval_run_id: str) -> EvalRun:
    found = db.get(EvalRun, eval_run_id)
    if found is None:
        raise ApiError(404, "eval_run_not_found", f"no eval run {eval_run_id}")
    return found


def set_out(db: Session, row: EvalSet, cases: int) -> dict[str, Any]:
    agent = db.get_one(Agent, row.agent_id)
    fields = ("id", "name", "description", "scoring", "created_by", "created_at")
    return {f: getattr(row, f) for f in fields} | {"agent": agent.name, "cases": cases}


def case_out(row: EvalCase, eval_set: str) -> dict[str, Any]:
    fields = (
        "id",
        "revision",
        "input",
        "expected",
        "tags",
        "source",
        "source_ref",
        "created_by",
        "created_at",
    )
    return {f: getattr(row, f) for f in fields} | {"eval_set": eval_set}
