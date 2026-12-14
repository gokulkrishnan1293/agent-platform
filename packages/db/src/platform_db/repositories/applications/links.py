"""Linking an agent to an application, and re-pinning it; the memory scope stays the same."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Agent, AgentVersion, Application, ApplicationAgent


@dataclass(frozen=True)
class Link:
    row: ApplicationAgent
    agent: Agent
    version: AgentVersion


def link_agent(
    db: Session,
    application: Application,
    agent: Agent,
    version: AgentVersion,
    memory_mode: str,
    policy: dict[str, Any] | None,
) -> ApplicationAgent:
    """Creates the link (and with it the empty scope `app/<application>/agent/<agent>`) or updates it."""
    row = db.get(ApplicationAgent, (application.id, agent.id), with_for_update=True)
    if row is None:
        row = ApplicationAgent(application_id=application.id, agent_id=agent.id)
        db.add(row)
    row.pinned_version_id, row.memory_mode, row.feedback_policy = version.id, memory_mode, policy
    row.updated_at = datetime.now(UTC)
    db.flush()
    return row


def _query(application_id: str) -> Any:
    return (
        select(ApplicationAgent, Agent, AgentVersion)
        .join(Agent, Agent.id == ApplicationAgent.agent_id)
        .join(AgentVersion, AgentVersion.id == ApplicationAgent.pinned_version_id)
        .where(ApplicationAgent.application_id == application_id)
    )


def links_of(db: Session, application_id: str) -> list[Link]:
    rows = db.execute(_query(application_id).order_by(Agent.name))
    return [Link(row, agent, version) for row, agent, version in rows]


def get_link(db: Session, application_id: str, agent_name: str) -> Link | None:
    found = db.execute(
        _query(application_id).where(Agent.name == agent_name, Agent.archived_at.is_(None))
    ).first()
    return Link(*found) if found else None


def pinned_by(db: Session, agent_id: str) -> list[dict[str, str]]:
    """Applications (not archived) linking this agent, with the version each pins."""
    query = (
        select(Application.name, AgentVersion.version, ApplicationAgent.memory_mode)
        .join(Application, Application.id == ApplicationAgent.application_id)
        .join(AgentVersion, AgentVersion.id == ApplicationAgent.pinned_version_id)
        .where(ApplicationAgent.agent_id == agent_id, Application.archived_at.is_(None))
        .order_by(Application.name)
    )
    return [dict(name=n, version=v, memory_mode=m) for n, v, m in db.execute(query)]
