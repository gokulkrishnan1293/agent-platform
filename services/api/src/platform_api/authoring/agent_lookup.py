"""Finding an agent, its draft and its versions for the /agents routes, with 404s in the API's error shape."""

from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_db.models import Agent, AgentDraft, AgentVersion
from platform_db.repositories.agents import agent_version, get_agent, get_draft


def find_agent(db: Session, name: str) -> Agent:
    agent = get_agent(db, name)
    if agent is None:
        raise ApiError(404, "agent_not_found", f"no agent named {name}")
    return agent


def find_draft(db: Session, agent: Agent) -> AgentDraft:
    draft = get_draft(db, agent)
    if draft is None:
        raise ApiError(404, "draft_not_found", f"agent {agent.name} has no draft")
    return draft


def find_agent_version(db: Session, agent: Agent, version: str) -> AgentVersion:
    found = agent_version(db, agent, version)
    if found is None:
        raise ApiError(404, "agent_version_not_found", f"agent {agent.name} has no version {version}")
    return found
