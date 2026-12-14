"""Published agent versions: list, read, deprecate. Immutable apart from status (a trigger enforces it)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Agent, AgentVersion
from platform_db.repositories.semver import semver_key


def agent_versions(db: Session, agent: Agent) -> list[AgentVersion]:
    """Newest first."""
    rows = db.scalars(select(AgentVersion).where(AgentVersion.agent_id == agent.id))
    return sorted(rows, key=lambda v: semver_key(v.version), reverse=True)


def agent_version(db: Session, agent: Agent, version: str) -> AgentVersion | None:
    query = select(AgentVersion).where(AgentVersion.agent_id == agent.id, AgentVersion.version == version)
    return db.scalar(query)


def latest_version(db: Session, agent: Agent) -> AgentVersion | None:
    versions = agent_versions(db, agent)
    return versions[0] if versions else None


def deprecate_version(db: Session, version: AgentVersion) -> AgentVersion:
    version.status = "deprecated"
    db.flush()
    return version
