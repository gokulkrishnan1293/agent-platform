"""/agents: list, create (with an empty draft), one agent with its versions (docs/12-api.md#registry)."""

from dataclasses import asdict

from fastapi import APIRouter, status
from sqlalchemy.exc import IntegrityError

from platform_api.authoring import empty_definition, find_agent, save
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.agents import AgentCreate, AgentDetail, AgentOut, AgentVersionSummary
from platform_db.repositories.agents import agent_versions, create_agent, list_agents, step_counts
from platform_db.repositories.applications import pinned_by

router = APIRouter(prefix="/agents", tags=["agents"])


def _summary(db: Db, name: str) -> AgentOut:
    return next(AgentOut.model_validate(asdict(a)) for a in list_agents(db) if a.name == name)


@router.get("", response_model=list[AgentOut])
def read_agents(db: Db) -> list[AgentOut]:
    return [AgentOut.model_validate(asdict(a)) for a in list_agents(db)]


@router.post("", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
def add_agent(body: AgentCreate, db: Db, models: Models, user: User) -> AgentOut:
    try:
        agent = create_agent(db, body.name, body.description, user)
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an agent named {body.name} already exists") from taken
    save(db, models, agent, empty_definition(body.name, body.description), user)
    db.commit()
    return _summary(db, body.name)


@router.get("/{name}", response_model=AgentDetail)
def read_agent(name: str, db: Db) -> AgentDetail:
    agent = find_agent(db, name)
    published = [
        AgentVersionSummary.model_validate(v, from_attributes=True) for v in agent_versions(db, agent)
    ]
    return AgentDetail(
        **_summary(db, name).model_dump(),
        published=published,
        step_counts=step_counts(db, agent),
        applications=pinned_by(db, agent.id),
    )
