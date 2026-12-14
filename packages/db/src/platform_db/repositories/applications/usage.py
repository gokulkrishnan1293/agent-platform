"""Which applications (not archived) use an agent, found in their definitions' agent steps by name."""

from collections.abc import Iterable
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Application, ApplicationDraft, ApplicationVersion

_ACTIVE = Application.archived_at.is_(None)


def _uses(definition: dict[str, Any], agent: str) -> bool:
    steps = definition.get("steps") or []
    return any(s.get("type") == "agent" and (s.get("agent") or {}).get("name") == agent for s in steps)


def _names(rows: Iterable[Any], agent: str) -> list[str]:
    return sorted({name for name, definition in rows if _uses(definition, agent)})


def running_agent(db: Session, agent: str) -> list[str]:
    """Applications whose live version runs the agent: deleting it is refused while there are any."""
    live = select(Application.name, ApplicationVersion.definition).join(
        ApplicationVersion, ApplicationVersion.id == Application.live_version_id
    )
    return _names(db.execute(live.where(_ACTIVE)).all(), agent)


def using_agent(db: Session, agent: str) -> list[str]:
    """Applications whose draft or any version pins the agent by name: renaming it is refused."""
    drafts = select(Application.name, ApplicationDraft.definition).join(
        ApplicationDraft, ApplicationDraft.application_id == Application.id
    )
    versions = select(Application.name, ApplicationVersion.definition).join(
        ApplicationVersion, ApplicationVersion.application_id == Application.id
    )
    rows = [*db.execute(drafts.where(_ACTIVE)).all(), *db.execute(versions.where(_ACTIVE)).all()]
    return _names(rows, agent)
