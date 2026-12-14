"""Listing one scope's memory items, newest first, filtered by kind and status."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_api.memory.serialize import to_view
from platform_db.models import Memory
from platform_db.repositories.memory import Scope


def browse_scope(
    db: Session, scope: Scope, kind: str | None, status: str | None, limit: int
) -> list[dict[str, Any]]:
    query = select(Memory).where(scope.where())
    for column, value in ((Memory.kind, kind), (Memory.status, status)):
        if value:
            query = query.where(column == value)
    items = db.scalars(query.order_by(Memory.created_at.desc(), Memory.id.desc()).limit(min(limit, 500)))
    return [to_view(item, scope.agent_name) for item in items]
