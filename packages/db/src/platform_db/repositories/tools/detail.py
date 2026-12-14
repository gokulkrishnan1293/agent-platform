"""One tool: every version with its schemas and users, and its most recent calls."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Run, RunEvent, Tool
from platform_db.repositories.semver import semver_key
from platform_db.repositories.tools.usage import agents_using


@dataclass(frozen=True)
class ToolVersionDetail:
    tool: Tool
    agents_using: list[str]


@dataclass(frozen=True)
class RecentCall:
    run_id: str
    mode: str
    version: str
    status: str
    ts: datetime
    duration_ms: int | None
    error: str | None


def tool_versions(db: Session, name: str) -> list[ToolVersionDetail]:
    """Newest first; empty when no tool has this name."""
    rows = db.scalars(select(Tool).where(Tool.name == name)).all()
    usage = agents_using(db, name)
    ordered = sorted(rows, key=lambda t: semver_key(t.version), reverse=True)
    return [ToolVersionDetail(tool=t, agents_using=usage.get((name, t.version), [])) for t in ordered]


def recent_calls(db: Session, name: str, limit: int = 20) -> list[RecentCall]:
    query = (
        select(RunEvent, Run.mode)
        .join(Run, Run.id == RunEvent.run_id)
        .where(RunEvent.kind == "tool_call", RunEvent.data["tool"].astext == name)
        .order_by(RunEvent.ts.desc(), RunEvent.seq.desc())
        .limit(limit)
    )
    return [
        RecentCall(
            run_id=event.run_id,
            mode=mode,
            version=event.data["version"],
            status=event.data["status"],
            ts=event.ts,
            duration_ms=event.duration_ms,
            error=event.data.get("error"),
        )
        for event, mode in db.execute(query)
    ]
