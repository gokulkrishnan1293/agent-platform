"""Finding memory items and scopes for the memory routes."""

from sqlalchemy.orm import Session

from platform_api.applications import find_application, find_link
from platform_api.authoring import find_agent
from platform_api.errors import ApiError
from platform_db.models import Agent, Memory
from platform_db.repositories.memory import Scope


def find_memory(db: Session, memory_id: str) -> tuple[Memory, Agent]:
    item = db.get(Memory, memory_id, with_for_update=True)
    if item is None:
        raise ApiError(404, "memory_not_found", f"no memory item {memory_id}")
    return item, db.get_one(Agent, item.agent_id)


def write_scope(db: Session, agent_name: str, application: str | None) -> Scope:
    """The playground's scope, or the application's when one is named (the agent must be linked to it)."""
    if application is None:
        return playground_scope(db, agent_name)
    link = find_link(db, find_application(db, application), agent_name)
    return Scope(link.agent.id, link.agent.name, link.row.application_id)


def playground_scope(db: Session, agent_name: str) -> Scope:
    agent = find_agent(db, agent_name)
    return Scope(agent.id, agent.name)
