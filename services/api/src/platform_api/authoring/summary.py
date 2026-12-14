"""One agent as the Agents grid shows it."""

from dataclasses import asdict

from sqlalchemy.orm import Session

from platform_api.schemas.agents import AgentOut
from platform_db.repositories.agents import list_agents


def agent_summary(db: Session, name: str) -> AgentOut:
    return next(AgentOut.model_validate(asdict(a)) for a in list_agents(db) if a.name == name)
