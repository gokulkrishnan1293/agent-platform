"""A person's actions on memory: approve, retire, address, edit, write by hand, reset (each audited)."""

from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from platform_core.memory import find_identifiers, text_hash
from platform_db.models import Memory, MemoryReview
from platform_db.repositories.memory.items import IdentifierFound, new_item
from platform_db.repositories.memory.scope import Scope

ALLOWED = {
    "approve": ({"lesson", "fact"}, {"candidate", "retired"}, "active"),
    "retire": ({"lesson", "fact", "correction"}, {"candidate", "active"}, "retired"),
    "address": ({"correction", "lesson"}, {"active", "candidate"}, "addressed"),
}


class NotAllowed(Exception):
    pass


def _audit(db: Session, item: Memory, action: str, user: str, note: str | None) -> None:
    item.updated_at = datetime.now(UTC)
    db.add(MemoryReview(memory_id=item.id, action=action, by=user, note=note))


def review(db: Session, item: Memory, action: str, user: str, note: str | None = None, version=None) -> None:
    kinds, before, after = ALLOWED[action]
    if item.kind not in kinds or item.status not in before:
        raise NotAllowed(f"cannot {action} a {item.status} {item.kind}")
    item.status = after
    if action == "approve":
        item.flag = None
    if action == "address":
        item.addressed_by_version = version
    _audit(db, item, action, user, note)


def edit(db: Session, item: Memory, text: str, user: str) -> None:
    if item.kind not in ("lesson", "fact"):
        raise NotAllowed("only lessons and facts can be edited")
    reasons = find_identifiers(text)
    if reasons:
        raise IdentifierFound(reasons)
    item.text, item.text_hash = text, text_hash(text)
    proposed = (item.body or {}).get("proposed_texts")
    if proposed:
        kept = [p for p in proposed if p.get("text") != text]
        item.body = dict(item.body or {}) | dict(proposed_texts=kept)
    _audit(db, item, "edit", user, None)


def write(db: Session, scope: Scope, kind: str, text: str, keys: dict, user: str, version: str) -> Memory:
    provenance = dict(agent_version=version, written_by="person", author=user)
    item = new_item(scope, kind, "active", text, version, provenance, refuse=True, keys=keys)
    db.add(item)
    db.flush()
    _audit(db, item, "create", user, None)
    return item


def reset(db: Session, scope: Scope) -> int:
    ids = list(db.scalars(select(Memory.id).where(scope.where())))
    db.execute(delete(Memory).where(Memory.id.in_(ids)))
    return len(ids)
