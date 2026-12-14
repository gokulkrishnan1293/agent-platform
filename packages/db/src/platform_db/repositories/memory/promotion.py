"""The promotion job: corrections with one signature in enough distinct cases become a candidate lesson."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.memory import lesson_text
from platform_db.models import Memory
from platform_db.repositories.memory.items import new_item
from platform_db.repositories.memory.scope import Scope


@dataclass(frozen=True)
class Policy:
    promote_after: int
    auto_activate: bool
    demote_margin: int
    version: str


def _common_keys(group: list[Memory]) -> dict[str, Any]:
    shared = dict(group[0].keys or {})
    for item in group[1:]:
        shared = {k: v for k, v in shared.items() if (item.keys or {}).get(k) == v}
    return shared


def _changes(group: list[Memory]) -> dict[str, tuple[Any, Any]]:
    seen: dict[str, Counter[str]] = defaultdict(Counter)
    for item in group:
        body = item.body or {}
        for field in body.get("changed_fields", []):
            pair = [(body.get("agent_value") or {}).get(field), (body.get("final_value") or {}).get(field)]
            seen[field][json.dumps(pair)] += 1
    return {f: tuple(json.loads(c.most_common(1)[0][0])) for f, c in seen.items()}  # type: ignore[misc]


def _lesson(scope: Scope, signature: str, group: list[Memory], cases: int, policy: Policy) -> Memory:
    body = group[0].body or {}
    text = lesson_text(body["collection"], body["outcome"], body.get("matched", {}), _changes(group), cases)
    provenance = dict(
        agent_version=policy.version,
        source_memory_ids=[c.id for c in group],
        case_keys=sorted({c.case_key for c in group if c.case_key}),
        written_by="promotion_job",
    )
    status = "active" if policy.auto_activate else "candidate"
    return new_item(
        scope, "lesson", status, text, policy.version, provenance, signature=signature,
        keys=_common_keys(group), case_count=cases, body=dict(collection=body["collection"]),
    )  # fmt: skip


def promote(db: Session, scope: Scope, policy: Policy) -> list[str]:
    """Ids of lessons created; existing lessons for a signature only gain cases and provenance."""
    db.execute(select(func.pg_advisory_xact_lock(func.hashtext(scope.label))))
    query = select(Memory).where(scope.where(), Memory.kind == "correction", Memory.status == "active")
    groups: dict[str, list[Memory]] = defaultdict(list)
    for item in db.scalars(query.order_by(Memory.created_at)):
        if item.signature:
            groups[item.signature].append(item)
    lessons = {
        m.signature: m for m in db.scalars(select(Memory).where(scope.where(), Memory.kind == "lesson"))
    }
    created = []
    for signature, group in groups.items():
        cases = len({c.case_key or c.id for c in group})
        lesson = lessons.get(signature)
        if lesson is not None:
            lesson.case_count = cases
            sources = [c.id for c in group]
            lesson.provenance = lesson.provenance | dict(source_memory_ids=sources)
        elif cases >= policy.promote_after:
            lesson = _lesson(scope, signature, group, cases, policy)
            db.add(lesson)
            created.append(lesson.id)
    _demote(db, scope, policy.demote_margin)
    return created


def _demote(db: Session, scope: Scope, margin: int) -> None:
    active = select(Memory).where(scope.where(), Memory.kind == "lesson", Memory.status == "active")
    for lesson in db.scalars(active.where(Memory.hurt - Memory.helped >= margin)):
        lesson.status, lesson.updated_at = "candidate", datetime.now(UTC)
        lesson.flag = f"demoted: hurt {lesson.hurt}, helped {lesson.helped}"
