"""/memory: browse a scope, reviewer actions, hand-written lessons and facts, reset (docs/12-api.md)."""

from typing import Literal

from fastapi import APIRouter
from sqlalchemy import select

from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.memory.lookup import find_memory, playground_scope
from platform_api.memory.serialize import to_view
from platform_api.schemas.memory import MemoryEdit, MemoryIn, ReviewIn
from platform_db.models import Agent, Memory, MemoryReview
from platform_db.repositories.agents import latest_version
from platform_db.repositories.memory import IdentifierFound, NotAllowed, edit, reset, review, write

router = APIRouter(tags=["memory"])


@router.get("/agents/{name}/memory")
def browse(name: str, db: Db, kind: str | None = None, status: str | None = None, limit: int = 200):
    scope = playground_scope(db, name)
    query = select(Memory).where(scope.where())
    for column, value in ((Memory.kind, kind), (Memory.status, status)):
        if value:
            query = query.where(column == value)
    items = db.scalars(query.order_by(Memory.created_at.desc(), Memory.id.desc()).limit(min(limit, 500)))
    return [to_view(item, name) for item in items]


@router.get("/memory/{memory_id}")
def read(memory_id: str, db: Db):
    item, agent = find_memory(db, memory_id)
    reviews = db.scalars(
        select(MemoryReview).where(MemoryReview.memory_id == item.id).order_by(MemoryReview.id)
    )
    history = [dict(action=r.action, by=r.by, note=r.note, at=r.at.isoformat()) for r in reviews]
    return to_view(item, agent.name) | {"reviews": history}


@router.post("/memory/{memory_id}/{action}")
def act(
    memory_id: str,
    action: Literal["approve", "retire", "address"],
    db: Db,
    user: User,
    body: ReviewIn | None = None,
):
    body = body or ReviewIn()
    item, agent = find_memory(db, memory_id)
    try:
        review(db, item, action, user, body.note, body.version)
    except NotAllowed as refused:
        raise ApiError(409, "not_allowed", str(refused)) from refused
    db.commit()
    return to_view(item, agent.name)


@router.patch("/memory/{memory_id}")
def change(memory_id: str, body: MemoryEdit, db: Db, user: User):
    item, agent = find_memory(db, memory_id)
    try:
        edit(db, item, body.text, user)
    except NotAllowed as refused:
        raise ApiError(409, "not_allowed", str(refused)) from refused
    except IdentifierFound as found:
        raise ApiError(422, "identifier_found", str(found), found.reasons) from found
    db.commit()
    return to_view(item, agent.name)


@router.post("/memory", status_code=201)
def add(body: MemoryIn, db: Db, user: User):
    scope = playground_scope(db, body.agent)
    version = latest_version(db, db.get_one(Agent, scope.agent_id))
    try:
        item = write(
            db, scope, body.kind, body.text, body.keys, user, version.version if version else "draft"
        )
    except IdentifierFound as found:
        raise ApiError(422, "identifier_found", str(found), found.reasons) from found
    db.commit()
    return to_view(item, body.agent)


@router.post("/agents/{name}/memory/reset")
def clear(name: str, db: Db):
    removed = reset(db, playground_scope(db, name))
    db.commit()
    return {"removed": removed}
