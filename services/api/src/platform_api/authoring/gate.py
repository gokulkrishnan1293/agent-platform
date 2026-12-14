"""The draft's gate check: its gating eval run, each metric against its minimum and the published baseline."""

from dataclasses import asdict
from typing import Any

from sqlalchemy.orm import Session

from platform_core.definitions.agents.eval_gate import EvalGate
from platform_core.evaluation import check_gate
from platform_db.models import Agent, AgentDraft
from platform_db.repositories.agents import latest_version
from platform_db.repositories.evals import eval_set_named, newest_succeeded


def gate_check(db: Session, agent: Agent, draft: AgentDraft) -> dict[str, Any]:
    """`configured` False means publishing needs an explicit ungated confirmation."""
    raw = draft.definition.get("eval_gate")
    if not raw:
        return {"configured": False, "passed": False, "reason": "no eval gate is configured", "rows": []}
    gate = EvalGate.model_validate(raw)
    out: dict[str, Any] = {"configured": True, "passed": False, "eval_set": gate.eval_set, "rows": []}
    eval_set = eval_set_named(db, agent.id, gate.eval_set)
    if eval_set is None:
        return out | {"reason": f"there is no eval set named {gate.eval_set}"}
    out["eval_set_id"] = eval_set.id
    run = newest_succeeded(db, eval_set.id, definition_hash=draft.definition_hash)
    if run is None:
        return out | {"reason": f"run evals on {gate.eval_set} for this draft first"}
    latest = latest_version(db, agent)
    baseline = newest_succeeded(db, eval_set.id, agent_version_id=latest.id) if latest else None
    check = check_gate(gate, run.summary or {}, baseline.summary if baseline else None)
    failing = [row.metric for row in check.rows if not row.passed]
    reason = "the gate is met" if check.passed else "below the gate on " + ", ".join(failing)
    return out | {
        "passed": check.passed,
        "reason": reason,
        "eval_run_id": run.id,
        "baseline_eval_run_id": baseline.id if baseline else None,
        "baseline_version": latest.version if baseline and latest else None,
        "rows": [asdict(row) for row in check.rows],
    }
