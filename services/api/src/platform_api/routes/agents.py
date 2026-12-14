"""/agents: list, create (with an empty draft), copy, one agent and its versions (docs/12-api.md#registry)."""

from fastapi import APIRouter, status
from sqlalchemy.exc import IntegrityError

from platform_api.authoring import empty_definition, find_agent, save
from platform_api.authoring.copy import agent_copy_source, copied_definition
from platform_api.authoring.summary import agent_summary
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.agents import AgentCreate, AgentDetail, AgentOut, AgentVersionSummary
from platform_api.schemas.copies import CopyIn
from platform_db.repositories.agents import agent_versions, create_agent, list_agents, step_counts
from platform_db.repositories.applications import pinned_by

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("", response_model=list[AgentOut])
def read_agents(db: Db) -> list[AgentOut]:
    return [AgentOut.model_validate(a, from_attributes=True) for a in list_agents(db)]


@router.post("", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
def add_agent(body: AgentCreate, db: Db, models: Models, user: User) -> AgentOut:
    try:
        agent = create_agent(db, body.name, body.description, user)
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an agent named {body.name} already exists") from taken
    save(db, models, agent, empty_definition(body.name, body.description), user)
    db.commit()
    return agent_summary(db, body.name)


@router.post("/{name}/copy", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
def copy_agent(name: str, body: CopyIn, db: Db, models: Models, user: User) -> AgentOut:
    """A new agent drafted from this one's newest version, without its eval gate; nothing else is copied."""
    source = find_agent(db, name)
    description = source.description if body.description is None else body.description
    definition = copied_definition(agent_copy_source(db, source), description, without=("eval_gate",))
    try:
        agent = create_agent(db, body.name, description, user)
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an agent named {body.name} already exists") from taken
    save(db, models, agent, definition, user)
    db.commit()
    return agent_summary(db, body.name)


@router.get("/{name}", response_model=AgentDetail)
def read_agent(name: str, db: Db) -> AgentDetail:
    agent = find_agent(db, name)
    published = [
        AgentVersionSummary.model_validate(v, from_attributes=True) for v in agent_versions(db, agent)
    ]
    return AgentDetail(
        **agent_summary(db, name).model_dump(),
        published=published,
        step_counts=step_counts(db, agent),
        applications=pinned_by(db, agent.id),
    )
