"""The memory tools for one run: `recall_memory` and `remember`, each in its own short transaction."""

from sqlalchemy import update
from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition, MemoryPolicy, RecallTool, RememberTool
from platform_core.memory import task_keys
from platform_core.runtime.memory_tools import MemoryAccess
from platform_db.models import Memory, Run
from platform_db.repositories.memory import Query, query_words, recall_frozen, search, snapshot_of_run
from platform_worker.episode import WRITES
from platform_worker.memory_writer import writer
from platform_worker.recall import scope_of
from platform_worker.run_items import loaded


def _found(item, score: float) -> dict:
    fields = ("id", "kind", "text", "status", "case_count")
    get = item.get if isinstance(item, dict) else lambda f: getattr(item, f)
    return {f: get(f) for f in fields} | dict(status=get("status") or "active", score=score)


def make_memory_access(engine, work, definition: AgentDefinition) -> MemoryAccess | None:
    """None when memory is off or the policy turns neither tool on."""
    policy = definition.memory or MemoryPolicy()
    recall_tool, remember_tool = policy.recall_tool or RecallTool(), policy.remember_tool or RememberTool()
    if work.memory_mode == "off" or not (recall_tool.enabled or remember_tool.enabled):
        return None
    keys = task_keys(policy, work.inputs)
    with Session(engine) as db:
        run = db.get_one(Run, work.run_id)
        scope, mode = scope_of(db, run), run.mode
    frozen = work.memory_mode == "frozen"

    async def search_memory(query: str, kinds: list[str], skip: list[str]) -> list[dict]:
        terms, limit = query_words(query), recall_tool.max_items
        with Session(engine) as db, db.begin():
            if frozen:
                snapshot = snapshot_of_run(db, work.run_id) or {"items": []}
                rows = recall_frozen(snapshot, keys, terms, 500, recall_tool.include_candidates)
                kept = [(i, s) for i, s in rows if i["kind"] in kinds and i["id"] not in skip][:limit]
                return [_found(item, score) for item, score in kept]
            q = Query(scope, keys, terms, kinds, recall_tool.include_candidates, skip, limit)
            found, given = search(db, q), loaded(db, work.run_id)
            new = [r.item.id for r in found if r.item.id not in given]
            if new:
                db.execute(update(Memory).where(Memory.id.in_(new)).values(uses=Memory.uses + 1))
            return [_found(r.item, r.score) for r in found]

    save = None
    if remember_tool.enabled and not frozen and mode in WRITES:
        save = writer(engine, work, definition, scope, keys, remember_tool)
    search_fn = search_memory if recall_tool.enabled else None
    return MemoryAccess(scope.label, search_fn, save, recall_tool, remember_tool)
