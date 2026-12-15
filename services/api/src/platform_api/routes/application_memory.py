"""Application memory: one agent's scope `app/<application>/agent/<agent>` (docs/06-memory.md#scopes)."""

from fastapi import APIRouter

from platform_api.applications import find_application
from platform_api.authoring import find_agent
from platform_api.deps import Db
from platform_api.memory.browse import browse_scope
from platform_db.repositories.memory import Scope

router = APIRouter(tags=["memory"])


@router.get("/applications/{name}/agents/{agent_name}/memory")
def browse(
    name: str,
    agent_name: str,
    db: Db,
    kind: str | None = None,
    status: str | None = None,
    written_by: str | None = None,
    limit: int = 200,
):
    """Readable after an agent is unlinked, too: removing a link never deletes memory."""
    application = find_application(db, name)
    agent = find_agent(db, agent_name)
    return browse_scope(db, Scope(agent.id, agent.name, application.id), kind, status, limit, written_by)
