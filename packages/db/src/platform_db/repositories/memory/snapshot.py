"""Frozen snapshots: what an eval run with memory `frozen` may load, fixed with its text when it starts."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.evaluation.normalise import fold
from platform_db.models import EvalResult, EvalRun
from platform_db.repositories.memory.recall import recall
from platform_db.repositories.memory.scope import Scope
from platform_db.repositories.memory.search import Query, search

SNAPSHOT_LIMIT = 500
FIELDS = ("id", "kind", "text", "keys", "helped", "hurt", "status", "case_count")


def take_snapshot(db: Session, scope: Scope, candidates: bool = False) -> dict[str, Any]:
    """With `candidates`, also the candidate lessons and facts `recall_memory` may return."""
    found = [r.item for r in recall(db, scope, None, [], SNAPSHOT_LIMIT)]
    if candidates:
        query = Query(scope, None, [], ["lesson", "fact"], True, [], SNAPSHOT_LIMIT)
        found += [r.item for r in search(db, query) if r.item.status == "candidate"]
    return dict(scope=scope.label, items=[{f: getattr(item, f) for f in FIELDS} for item in found])


def snapshot_of_run(db: Session, run_id: str) -> dict[str, Any] | None:
    query = select(EvalRun.memory_snapshot).join(EvalResult, EvalResult.eval_run_id == EvalRun.id)
    return db.scalar(query.where(EvalResult.run_id == run_id))


def recall_frozen(
    snapshot: dict[str, Any], keys: dict[str, Any], terms: list[str], limit: int, candidates: bool = False
) -> list[tuple[dict[str, Any], float]]:
    """The same filter and order as `recall`, over the snapshot; the score counts matching terms.

    Candidates (in snapshots taken for `recall_memory`) are left out unless `candidates` is set."""
    wanted = [fold(t) for t in terms]
    scored = []
    for item in snapshot.get("items", []):
        if item.get("status") == "candidate" and not candidates:
            continue
        if any(keys.get(k) != v for k, v in (item.get("keys") or {}).items()):
            continue
        words = set(fold(item["text"]).split())
        score = float(sum(term in words for term in wanted))
        if wanted and not score:
            continue
        net = item.get("helped", 0) - item.get("hurt", 0)
        scored.append((item["kind"] == "correction", -score, -net, item, score))
    scored.sort(key=lambda row: row[:3])
    return [(row[3], row[4]) for row in scored[: max(limit, 0)]]
