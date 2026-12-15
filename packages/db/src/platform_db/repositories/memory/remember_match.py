"""How `remember` finds the same lesson: the item named by `same_as`, the same folded text, or a like one."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy import Select, cast, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from platform_core.memory import text_hash
from platform_db.models import Memory
from platform_db.repositories.memory.scope import Scope

MATCHABLE = ("candidate", "active", "retired")


@dataclass(frozen=True)
class Match:
    item: Memory
    by: str
    """`same_as`, `hash` or `similar`."""
    similarity: float | None = None


def _candidates(scope: Scope, keys: dict[str, Any]) -> Select[tuple[Memory]]:
    """Lessons and facts that apply to this run: in its scope, with keys its task keys include."""
    return select(Memory).where(
        scope.where(),
        Memory.kind.in_(("lesson", "fact")),
        Memory.status.in_(MATCHABLE),
        Memory.keys.contained_by(cast(keys, JSONB)),
    )


def find_match(
    db: Session, scope: Scope, keys: dict[str, Any], text: str, same_as: str | None, threshold: float
) -> Match | None:
    base = _candidates(scope, keys)
    if same_as:
        named = db.scalar(base.where(Memory.id == same_as))
        if named is not None:
            return Match(named, "same_as")
    exact = db.scalar(base.where(Memory.text_hash == text_hash(text)).order_by(Memory.created_at).limit(1))
    if exact is not None:
        return Match(exact, "hash", 1.0)
    similarity = func.similarity(Memory.text, text)
    query = base.add_columns(similarity).where(similarity >= threshold, Memory.text != "")
    row = db.execute(query.order_by(similarity.desc(), Memory.created_at).limit(1)).first()
    return Match(row[0], "similar", round(float(row[1]), 3)) if row else None
