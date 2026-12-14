from fastapi import APIRouter
from sqlalchemy import func

from platform_api.authoring import find_agent
from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.schemas.runs import SessionRequest
from platform_core.ids import IdPrefix, new_id
from platform_db.models import PlaygroundSession

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", status_code=201)
def start(body: SessionRequest, db: Db, user: User):
    agent = find_agent(db, body.agent)
    session = PlaygroundSession(id=new_id(IdPrefix.SESSION), agent_id=agent.id, created_by=user)
    db.add(session)
    db.commit()
    return {"id": session.id, "started_at": session.started_at, "agent": body.agent}


@router.delete("/{session_id}")
def end(session_id: str, db: Db, user: User):
    session = db.get(PlaygroundSession, session_id, with_for_update=True)
    if not session or session.created_by != user:
        raise ApiError(404, "not_found", "Session not found")
    if not session.ended_at:
        session.ended_at = func.now()
    db.commit()
    return {"id": session.id, "ended_at": session.ended_at}
