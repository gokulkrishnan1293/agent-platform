"""An eval run with its per-case results, and two eval runs compared case by case."""

from typing import Any

from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_db.models import Agent, AgentVersion, EvalRun, EvalSet
from platform_db.repositories.evals import results_of


def eval_run_out(db: Session, row: EvalRun, results: bool = True) -> dict[str, Any]:
    version = db.get(AgentVersion, row.agent_version_id) if row.agent_version_id else None
    fields = ("id", "definition_hash", "memory_mode", "concurrency", "status", "summary", "created_by")
    data = {f: getattr(row, f) for f in fields} | {
        "eval_set": db.get_one(EvalSet, row.eval_set_id).name,
        "eval_set_id": row.eval_set_id,
        "agent": db.get_one(Agent, row.agent_id).name,
        "agent_version": version.version if version else "draft",
        "started_at": row.created_at,
        "ended_at": row.ended_at,
    }
    rows = results_of(db, row.id)
    data["progress"] = {"cases": len(rows), "scored": sum(r.scored_at is not None for r, _, _ in rows)}
    if results:
        data["results"] = [
            {
                "case_id": result.eval_case_id,
                "case_revision": result.case_revision,
                "tags": case.tags,
                "run_id": run.id,
                "run_status": run.status,
                "score": result.score,
                "passed": result.passed,
                "metrics": result.metrics,
                "diff": result.diff,
                "usage": run.usage,
            }
            for result, run, case in rows
        ]
    return data


def _usage(case: dict[str, Any], key: str) -> float:
    usage = case.get("usage") or {}
    if key == "tokens":
        return usage.get("tokens_in", 0) + usage.get("tokens_out", 0)
    return usage.get(key, 0)


def compare(db: Session, a: EvalRun, b: EvalRun) -> dict[str, Any]:
    if a.eval_set_id != b.eval_set_id:
        raise ApiError(422, "different_sets", "compare eval runs on the same eval set")
    left, right = eval_run_out(db, a), eval_run_out(db, b)
    before = {r["case_id"]: r for r in left["results"]}
    cases = []
    for case in right["results"]:
        old = before.get(case["case_id"])
        if old is None or old["score"] is None or case["score"] is None:
            continue
        deltas = {key: _usage(case, key) - _usage(old, key) for key in ("tokens", "duration_ms")}
        flipped = None if old["passed"] == case["passed"] else ("fixed" if case["passed"] else "broke")
        cases.append(
            {"case_id": case["case_id"], "a": old, "b": case, "delta": case["score"] - old["score"]}
            | {"flipped": flipped, "usage_delta": deltas}
        )
    metrics = sorted(
        set((left["summary"] or {}).get("metrics", {})) | set((right["summary"] or {}).get("metrics", {}))
    )
    for side in (left, right):
        side.pop("results")
    return {"a": left, "b": right, "metrics": metrics, "cases": cases}
