"""`write_episode`: built by code from the run's events when a run with memory `on` succeeds (stage 1)."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition, AgentStep
from platform_core.memory import Event, episode_body, episode_text, task_keys
from platform_db.models import Episode, Memory, Run, RunEvent, RunItem
from platform_db.repositories.memory.items import new_item
from platform_db.repositories.memory.scope import Scope

DEFAULT_WINDOW = timedelta(days=30)
"""The playground's feedback window, and an application's when its policy names none."""


def skill_refs(definition: AgentDefinition) -> list[dict[str, Any]]:
    refs = {s.skill.name: s.skill.to_json() for s in definition.steps if isinstance(s, AgentStep)}
    return list(refs.values())


def write_episode(
    db: Session,
    run: Run,
    definition: AgentDefinition,
    scope: Scope,
    version: str,
    window: timedelta = DEFAULT_WINDOW,
) -> Memory:
    rows = db.scalars(select(RunEvent).where(RunEvent.run_id == run.id).order_by(RunEvent.seq))
    events = [Event(e.kind, e.step_id, e.data or {}) for e in rows]
    body = episode_body(events, run.output, run.usage)
    items = Counter(db.scalars(select(RunItem.collection).where(RunItem.run_id == run.id)))
    keys = task_keys(definition.memory, run.input)
    due = datetime.now(UTC) + window
    body |= dict(run_id=run.id, review_status="awaiting_feedback", review_due_at=due.isoformat())
    provenance = dict(
        agent_version=version,
        skill_versions=skill_refs(definition),
        run_ids=[run.id],
        case_keys=[run.case_key] if run.case_key else [],
        written_by="write_episode",
    )
    item = new_item(
        scope,
        "episode",
        "active",
        episode_text(keys, body, dict(items)),
        version,
        provenance,
        body=body,
        keys=keys,
        case_key=run.case_key,
        skill_versions=provenance["skill_versions"],
    )
    db.add(item)
    db.flush()
    db.add(Episode(memory_id=item.id, run_id=run.id, case_key=run.case_key, review_due_at=due))
    return item
