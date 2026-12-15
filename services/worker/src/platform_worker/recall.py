"""`load_memory` for one run: scope, policy terms, frozen snapshots, `uses`, and the `memory_read` event."""

from typing import Any

from sqlalchemy import update
from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition, MemoryPolicy
from platform_core.memory import search_terms, task_keys
from platform_core.runtime import Runner
from platform_db.models import Agent, Memory, Run
from platform_db.repositories.memory import Scope, recall, recall_frozen, snapshot_of_run


def scope_of(db: Session, run: Run) -> Scope:
    agent = db.get_one(Agent, run.agent_id)
    return Scope(agent.id, agent.name, run.application_id)


def _find(db: Session, run: Run, definition: AgentDefinition, value: dict[str, Any]) -> tuple[str, list]:
    policy = definition.memory or MemoryPolicy()
    keys, terms = task_keys(policy, value), search_terms(policy, value)
    scope = scope_of(db, run)
    if run.memory_mode == "frozen":
        snapshot = snapshot_of_run(db, run.id) or {"scope": scope.label, "items": []}
        found = recall_frozen(snapshot, keys, terms, policy.max_items)
        return snapshot["scope"], [(item, score) for item, score in found]
    rows = recall(db, scope, keys, terms, policy.max_items)
    ids = [r.item.id for r in rows]
    if ids:
        db.execute(update(Memory).where(Memory.id.in_(ids)).values(uses=Memory.uses + 1))
    items = [(dict(id=r.item.id, kind=r.item.kind, text=r.item.text), r.score) for r in rows]
    return scope.label, items


def make_recall(engine, work, definition: AgentDefinition, runner: Runner):
    """None when memory is off, so `load_memory` loads nothing and writes no event."""
    if work.memory_mode == "off":
        return None

    async def load(value: dict[str, Any]) -> list[dict[str, Any]]:
        with Session(engine) as db, db.begin():
            scope, found = _find(db, db.get_one(Run, work.run_id), definition, value)
        items = [dict(id=item["id"], kind=item["kind"], text=item["text"]) for item, _ in found]
        ranked = [
            dict(memory_id=item["id"], kind=item["kind"], rank=i, score=score)
            for i, (item, score) in enumerate(found, start=1)
        ]
        runner.emit(
            "memory_read", dict(scope=scope, source="load_memory", items=ranked), "load_memory", None, None
        )
        runner.memory = items
        return items

    return load
