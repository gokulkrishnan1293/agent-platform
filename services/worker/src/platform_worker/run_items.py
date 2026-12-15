"""`validate_output`'s bookkeeping: one `run_items` row per output item, with the memory it cited."""

from sqlalchemy import select

from platform_core.definitions.agents import item_collections
from platform_core.ids import IdPrefix, new_id
from platform_db.models import RunEvent, RunItem
from platform_db.repositories.runs import append


def loaded(db, run_id: str) -> set[str]:
    """Memory ids the run was given: every `memory_read` event, from `load_memory` and `recall_memory`."""
    query = select(RunEvent.data).where(RunEvent.run_id == run_id, RunEvent.kind == "memory_read")
    return {item["memory_id"] for data in db.scalars(query) for item in (data or {}).get("items", [])}


def write_items(db, run, definition, citations) -> None:
    producer = definition.get("output", f"$steps.{definition['steps'][-1]['id']}").split(".")
    source = producer[1] if producer[0] == "$steps" else "input"
    mapped = any(s["id"] == source and s.get("for_each") for s in definition["steps"])
    given = loaded(db, run.id) if any(any(c) for c in citations.values()) else set()
    dropped = 0
    for name, spec in item_collections(definition["output_schema"]).items():
        values = run.output
        for key in spec.path.split("."):
            values = values.get(key) if isinstance(values, dict) else None
        if not isinstance(values, list):
            continue
        cited = citations.get(name, [])
        for i in range(len(values)):
            used = cited[i] if i < len(cited) else []
            kept = list(dict.fromkeys(m for m in used if m in given))
            dropped += len(used) - len(kept)
            db.add(
                RunItem(
                    item_id=new_id(IdPrefix.RUN_ITEM),
                    run_id=run.id,
                    collection=name,
                    index=i,
                    producer_step=source,
                    item_index=i if mapped else None,
                    memory_used=kept,
                )
            )
    if dropped:
        append(
            db,
            run,
            "log",
            dict(level="warning", message=f"Dropped {dropped} memory ids that were not loaded"),
        )
