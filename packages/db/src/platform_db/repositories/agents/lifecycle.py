"""Renaming and deleting (archiving) an agent (docs/03-agents.md#versions-drafts-and-publishing)."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from platform_db.models import Agent


def rename_agent(db: Session, agent: Agent, name: str) -> None:
    """Only the name changes: versions, runs and memory follow the id. The caller re-saves the draft."""
    agent.name = name
    db.flush()


def archive_agent(db: Session, agent: Agent) -> None:
    """Delete: the agent leaves every lookup by name and its name is free; its history is kept."""
    agent.archived_at = datetime.now(UTC)
    db.flush()
