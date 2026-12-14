"""Agents: create (with an empty draft), find and list for the Agents grid."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Agent, AgentDraft, AgentVersion, Memory
from platform_db.repositories.agents.activity import activity
from platform_db.repositories.semver import semver_key


@dataclass(frozen=True)
class AgentSummary:
    name: str
    description: str
    owner: str
    created_at: datetime
    latest_version: str | None
    """Newest published (or deprecated) version."""
    versions: int
    draft_updated_at: datetime | None
    draft_errors: int
    steps: int
    activity: dict
    to_review: int = 0
    """Candidate lessons and facts waiting in the agent's playground memory."""


def create_agent(db: Session, name: str, description: str, user: str) -> Agent:
    agent = Agent(id=new_id(IdPrefix.AGENT), name=name, description=description, owner=user)
    db.add(agent)
    db.flush()
    return agent


def get_agent(db: Session, name: str) -> Agent | None:
    return db.scalar(select(Agent).where(Agent.name == name, Agent.archived_at.is_(None)))


def list_agents(db: Session) -> list[AgentSummary]:
    versions: dict[str, list[str]] = {}
    for agent_id, version in db.execute(select(AgentVersion.agent_id, AgentVersion.version)):
        versions.setdefault(agent_id, []).append(version)
    drafts = {d.agent_id: d for d in db.scalars(select(AgentDraft))}
    totals = activity(db)
    waiting = select(Memory.agent_id, func.count()).where(
        Memory.status == "candidate", Memory.application_id.is_(None)
    )
    reviews: dict[str, int] = {a: n for a, n in db.execute(waiting.group_by(Memory.agent_id))}
    summaries = []
    for agent in db.scalars(select(Agent).where(Agent.archived_at.is_(None)).order_by(Agent.name)):
        mine, draft = versions.get(agent.id, []), drafts.get(agent.id)
        summaries.append(
            AgentSummary(
                name=agent.name,
                activity=totals.get(agent.id, {}),
                description=agent.description,
                owner=agent.owner,
                created_at=agent.created_at,
                latest_version=max(mine, key=semver_key, default=None),
                versions=len(mine),
                draft_updated_at=draft.updated_at if draft else None,
                draft_errors=_errors(draft.validation if draft else None),
                steps=len((draft.definition if draft else {}).get("steps") or []),
                to_review=reviews.get(agent.id, 0),
            )
        )
    return summaries


def _errors(validation: dict[str, Any] | None) -> int:
    problems = (validation or {}).get("problems") or []
    return sum(1 for p in problems if p.get("severity") == "error")
