"""Write the registry's tool definitions to `tools`: add, update, flag code edits, mark the rest missing."""

from dataclasses import dataclass, field

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.definitions.tools import ToolDefinition
from platform_db.models import Tool

SYNC_LOCK = 0x700C5
"""Advisory lock key: API and worker syncing at the same moment take turns."""


@dataclass
class SyncReport:
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    code_changed: list[str] = field(default_factory=list)
    """Same name@version, different code_hash: edited without a version bump."""
    missing: list[str] = field(default_factory=list)


def sync_tools(db: Session, definitions: list[ToolDefinition]) -> SyncReport:
    db.execute(select(func.pg_advisory_xact_lock(SYNC_LOCK)))
    rows = {(row.name, row.version): row for row in db.scalars(select(Tool).with_for_update())}
    report = SyncReport()
    for definition in definitions:
        key = f"{definition.name}@{definition.version}"
        row = rows.pop((definition.name, definition.version), None)
        if row is None:
            row = Tool(name=definition.name, version=definition.version)
            db.add(row)
            report.added.append(key)
        else:
            report.updated.append(key)
            if row.code_hash != definition.code_hash:
                row.code_changed_at = func.now()  # type: ignore[assignment]
                report.code_changed.append(key)
        row.description = definition.description
        row.tags = definition.tags or []
        row.side_effects = definition.side_effects
        row.input_schema = definition.input_schema
        row.output_schema = definition.output_schema
        row.code_hash = definition.code_hash
        row.status = definition.status
        row.synced_at = func.now()  # type: ignore[assignment]
    for row in rows.values():
        if row.status != "missing":
            row.status = "missing"
            report.missing.append(f"{row.name}@{row.version}")
    db.flush()
    return report
