"""/agents/{name}/versions/{version}: one published version, and deprecating it."""

from fastapi import APIRouter

from platform_api.authoring import find_agent, find_agent_version
from platform_api.deps import Db
from platform_api.schemas.agents import AgentVersionOut
from platform_db.repositories.agents import deprecate_version

router = APIRouter(prefix="/agents/{name}/versions", tags=["agents"])


@router.get("/{version}", response_model=AgentVersionOut)
def read_version(name: str, version: str, db: Db) -> AgentVersionOut:
    found = find_agent_version(db, find_agent(db, name), version)
    return AgentVersionOut.model_validate(found, from_attributes=True)


@router.post("/{version}/deprecate", response_model=AgentVersionOut)
def deprecate(name: str, version: str, db: Db) -> AgentVersionOut:
    found = deprecate_version(db, find_agent_version(db, find_agent(db, name), version))
    db.commit()
    return AgentVersionOut.model_validate(found, from_attributes=True)
