"""An agent's one editable draft (docs/03-agents.md#versions-drafts-and-publishing)."""

from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from platform_db.models import Agent, AgentDraft


def get_draft(db: Session, agent: Agent) -> AgentDraft | None:
    return db.get(AgentDraft, agent.id)


def save_draft(
    db: Session,
    agent: Agent,
    definition: dict[str, Any],
    definition_hash: str,
    validation: dict[str, Any],
    user: str,
) -> AgentDraft:
    """Store the draft as given, with its validation result, whether or not it has problems."""
    draft = get_draft(db, agent)
    if draft is None:
        draft = AgentDraft(agent_id=agent.id)
        db.add(draft)
    draft.definition, draft.definition_hash, draft.validation = definition, definition_hash, validation
    draft.updated_by, draft.updated_at = user, func.now()  # type: ignore[assignment]
    if agent.description != (definition.get("description") or ""):
        agent.description = definition.get("description") or ""
    db.flush()
    db.refresh(draft)
    return draft
