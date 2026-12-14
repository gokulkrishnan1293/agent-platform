"""/agents/{name}: rename and delete (archive) (docs/03-agents.md#versions-drafts-and-publishing)."""

from fastapi import APIRouter, Response, status
from sqlalchemy.exc import IntegrityError

from platform_api.authoring import find_agent, find_draft, save
from platform_api.authoring.summary import agent_summary
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.agents import AgentOut, AgentRename
from platform_db.repositories.agents import archive_agent, rename_agent
from platform_db.repositories.applications import running_agent, using_agent

router = APIRouter(prefix="/agents", tags=["agents"])


def _in_use(name: str, applications: list[str], doing: str) -> ApiError:
    listed = ", ".join(applications)
    details = [{"application": a} for a in applications]
    return ApiError(409, "agent_in_use", f"can't {doing} {name}: used by {listed}", details)


@router.patch("/{name}", response_model=AgentOut)
def rename(name: str, body: AgentRename, db: Db, models: Models, user: User) -> AgentOut:
    """Applications pin agents by name, so an agent any of them uses keeps its name."""
    agent = find_agent(db, name)
    if body.name == name:
        return agent_summary(db, name)
    if applications := using_agent(db, name):
        raise _in_use(name, applications, "rename")
    try:
        rename_agent(db, agent, body.name)
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an agent named {body.name} already exists") from taken
    save(db, models, agent, find_draft(db, agent).definition, user)
    db.commit()
    return agent_summary(db, body.name)


@router.delete("/{name}", status_code=status.HTTP_204_NO_CONTENT)
def delete(name: str, db: Db) -> Response:
    """Archives the agent; refused while an application's live version runs it."""
    agent = find_agent(db, name)
    if applications := running_agent(db, name):
        raise _in_use(name, applications, "delete")
    archive_agent(db, agent)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
