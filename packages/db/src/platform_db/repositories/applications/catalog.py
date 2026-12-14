"""The registry as application validation sees it: tools, skills and models, plus agent versions."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.authoring.applications import AgentVersionInfo
from platform_db.models import Agent, AgentVersion
from platform_db.repositories.agents import DbDraftCatalog


class DbApplicationCatalog(DbDraftCatalog):
    """Implements `ApplicationCatalog`; agent versions are read when asked, once each."""

    def __init__(self, db: Session, models: list[str] | None) -> None:
        super().__init__(db, models)
        self._db = db
        self._agents: dict[tuple[str, str], AgentVersionInfo | None] = {}

    def agent_version(self, name: str, version: str) -> AgentVersionInfo | None:
        key = (name, version)
        if key not in self._agents:
            query = (
                select(AgentVersion)
                .join(Agent, Agent.id == AgentVersion.agent_id)
                .where(Agent.name == name, Agent.archived_at.is_(None), AgentVersion.version == version)
            )
            row = self._db.scalar(query)
            info = AgentVersionInfo(name, row.version, row.status, row.definition) if row else None
            self._agents[key] = info
        return self._agents[key]
