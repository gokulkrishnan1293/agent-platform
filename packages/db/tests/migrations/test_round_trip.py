"""Migrations apply, reverse and re-apply cleanly, and leave the database matching the models."""

from typing import Any

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import inspect

from platform_db import Base

REGISTRY_TABLES = {
    "users",
    "tools",
    "skills",
    "skill_versions",
    "agents",
    "agent_drafts",
    "agent_versions",
    "agent_version_tools",
    "agent_version_skills",
}
RUN_TABLES = {"sessions", "runs", "run_items", "run_events", "jobs", "blobs"}
EVAL_TABLES = {"eval_sets", "eval_cases", "eval_runs", "eval_results"}
MEMORY_TABLES = {"memories", "episodes", "memory_reviews", "feedback", "feedback_items"}
APP_TABLES = {"applications", "application_agents"}
APP_VERSION_TABLES = {"application_drafts", "application_versions"}
ALL = REGISTRY_TABLES | RUN_TABLES | EVAL_TABLES | MEMORY_TABLES | APP_TABLES | APP_VERSION_TABLES

pytestmark = pytest.mark.db


def _tables(migrate: Any) -> set[str]:
    return set(inspect(migrate.engine).get_table_names()) - {"alembic_version"}


def test_upgrade_downgrade_upgrade(migrate: Any) -> None:
    migrate.to("head")
    assert _tables(migrate) == ALL
    migrate.to("0007", down=True)
    assert "archived_at" not in {c["name"] for c in inspect(migrate.engine).get_columns("applications")}
    migrate.to("0006", down=True)
    assert _tables(migrate) == ALL - APP_VERSION_TABLES
    assert "parent_run_id" not in {c["name"] for c in inspect(migrate.engine).get_columns("runs")}
    migrate.to("0005", down=True)
    assert _tables(migrate) == ALL - APP_TABLES - APP_VERSION_TABLES
    migrate.to("0004", down=True)
    assert _tables(migrate) == REGISTRY_TABLES | RUN_TABLES | EVAL_TABLES
    migrate.to("0003", down=True)
    assert _tables(migrate) == REGISTRY_TABLES | RUN_TABLES
    migrate.to("0002", down=True)
    assert "note" not in {c["name"] for c in inspect(migrate.engine).get_columns("agent_versions")}
    migrate.to("0001", down=True)
    assert _tables(migrate) == REGISTRY_TABLES
    migrate.to("0000", down=True)
    assert _tables(migrate) == set()
    migrate.to("head")
    assert _tables(migrate) == ALL


def test_models_match_migrated_database(migrate: Any) -> None:
    migrate.to("head")
    with migrate.engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []
