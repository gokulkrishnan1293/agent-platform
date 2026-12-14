"""Sync at process start (API and worker), or log why not: an unreachable database must not stop startup."""

import logging

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from platform_core.definitions.tools import ToolDefinition
from platform_db.repositories.tools.sync import SyncReport, sync_tools


def sync_at_startup(
    engine: Engine, definitions: list[ToolDefinition], log: logging.Logger
) -> SyncReport | None:
    try:
        with Session(engine) as db, db.begin():
            report = sync_tools(db, definitions)
    except SQLAlchemyError as error:
        log.warning("tool sync skipped: %s", error)
        return None
    log.info(
        "tools synced: %d added, %d updated, %d missing, code changed without a bump: %s",
        len(report.added),
        len(report.updated),
        len(report.missing),
        ", ".join(report.code_changed) or "none",
    )
    return report
