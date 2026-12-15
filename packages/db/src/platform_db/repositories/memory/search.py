"""`recall_memory`'s query: `load_memory`'s filters, the model's words, and candidates on request."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy import and_, case, cast, func, literal, or_, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from platform_db.models import Memory
from platform_db.repositories.memory.recall import Recalled, any_term
from platform_db.repositories.memory.scope import Scope


@dataclass(frozen=True)
class Query:
    scope: Scope
    keys: dict[str, Any] | None
    """The run's task keys; None keeps every item (snapshots)."""
    terms: list[str]
    kinds: list[str]
    candidates: bool
    skip: list[str]
    limit: int


def search(db: Session, q: Query) -> list[Recalled]:
    shown = Memory.status == "active"
    if q.candidates:
        shown = or_(shown, and_(Memory.status == "candidate", Memory.kind.in_(("lesson", "fact"))))
    query = select(Memory).where(
        q.scope.where(),
        Memory.kind.in_([k for k in q.kinds if k != "episode"]),
        shown,
        Memory.text != "",
        or_(Memory.expires_at.is_(None), Memory.expires_at > func.now()),
    )
    if q.skip:
        query = query.where(Memory.id.not_in(q.skip))
    if q.keys is not None:
        query = query.where(Memory.keys.contained_by(cast(q.keys, JSONB)))
    score: Any = literal(0.0)
    if q.terms:
        found = any_term(q.terms)
        score = func.ts_rank(Memory.tsv, found)
        query = query.where(Memory.tsv.op("@@")(found))
    query = query.add_columns(score).order_by(
        score.desc(),
        case((Memory.status == "active", 0), else_=1),
        (Memory.helped - Memory.hurt).desc(),
        Memory.created_at.desc(),
        Memory.id,
    )
    rows = db.execute(query.limit(max(q.limit, 0))).all()
    return [Recalled(item, rank, float(value)) for rank, (item, value) in enumerate(rows, start=1)]


def query_words(query: str, limit: int = 30) -> list[str]:
    """The model's query as search terms: its words, once each."""
    return list(dict.fromkeys(word for word in query.split() if word.strip()))[:limit]
