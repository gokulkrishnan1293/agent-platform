"""The Tools catalog: one row per tool name, described by its newest version that isn't missing."""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Tool
from platform_db.repositories.semver import semver_key
from platform_db.repositories.tools.metrics import ToolMetrics, tool_metrics
from platform_db.repositories.tools.usage import agents_using


@dataclass(frozen=True)
class CatalogRow:
    name: str
    description: str
    latest_version: str
    versions: list[str]
    tags: list[str]
    side_effects: str
    status: str
    code_changed: bool
    agents_using: int
    metrics: ToolMetrics


def _latest(versions: list[Tool]) -> Tool:
    present = [t for t in versions if t.status != "missing"] or versions
    return max(present, key=lambda t: semver_key(t.version))


def list_catalog(db: Session) -> list[CatalogRow]:
    by_name: dict[str, list[Tool]] = {}
    for row in db.scalars(select(Tool)):
        by_name.setdefault(row.name, []).append(row)
    metrics, usage = tool_metrics(db), agents_using(db)
    catalog = []
    for name in sorted(by_name):
        versions = sorted(by_name[name], key=lambda t: semver_key(t.version))
        latest = _latest(versions)
        catalog.append(
            CatalogRow(
                name=name,
                description=latest.description,
                latest_version=latest.version,
                versions=[t.version for t in versions],
                tags=list(latest.tags),
                side_effects=latest.side_effects,
                status=latest.status,
                code_changed=any(t.code_changed_at is not None for t in versions),
                agents_using=len({h for t in versions for h in usage.get((name, t.version), [])}),
                metrics=metrics.get(name, ToolMetrics()),
            )
        )
    return catalog
