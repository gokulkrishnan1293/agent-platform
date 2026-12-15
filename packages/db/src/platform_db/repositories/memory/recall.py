"""`load_memory`'s query: filter by scope, status, keys and expiry; full-text search; rank and cap."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy import case, cast, func, literal, or_, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from platform_db.models import Memory
from platform_db.repositories.memory.scope import Scope


@dataclass(frozen=True)
class Recalled:
    item: Memory
    rank: int
    score: float


def any_term(terms: list[str]) -> Any:
    """A tsquery matching any of the terms (`simple` configuration, so codes stay whole)."""
    queries = [func.plainto_tsquery("simple", term) for term in terms]
    combined = queries[0]
    for query in queries[1:]:
        combined = combined.op("||")(query)
    return combined


def recall(
    db: Session,
    scope: Scope,
    keys: dict[str, Any] | None,
    terms: list[str],
    limit: int,
) -> list[Recalled]:
    """`keys` None skips the task-key filter (snapshots keep every item and filter when they are read)."""
    if limit <= 0:
        return []
    score: Any = literal(0.0)
    query = select(Memory).where(
        scope.where(),
        Memory.kind != "episode",
        Memory.status == "active",
        Memory.text != "",
        or_(Memory.expires_at.is_(None), Memory.expires_at > func.now()),
    )
    if keys is not None:
        query = query.where(Memory.keys.contained_by(cast(keys, JSONB)))
    if terms:
        search = any_term(terms)
        score = func.ts_rank(Memory.tsv, search)
        query = query.where(Memory.tsv.op("@@")(search))
    query = query.add_columns(score).order_by(
        case((Memory.kind == "correction", 1), else_=0),
        score.desc(),
        (Memory.helped - Memory.hurt).desc(),
        Memory.created_at.desc(),
        Memory.id,
    )
    rows = db.execute(query.limit(limit)).all()
    return [Recalled(item, rank, float(found)) for rank, (item, found) in enumerate(rows, start=1)]
