"""Migration 0007: application versions are immutable; workflow and child runs fit the run check."""

import pytest
from sqlalchemy import Connection, text
from sqlalchemy.exc import IntegrityError

from .app_versions_seed import conn, live_of

pytestmark = pytest.mark.db
__all__ = ["conn"]

RUN = (
    "INSERT INTO runs (id, agent_id, mode, memory_mode, input, status, created_by, application_id,"
    " application_version_id, case_key, parent_run_id, parent_step_id)"
    " VALUES (:id, :agent, 'application', 'on', '{}', 'queued', 'local', 'app_1', :version, :case_key,"
    " :parent, :step)"
)


def test_application_version_only_status_may_change(conn: Connection) -> None:
    conn.execute(text("UPDATE application_versions SET status = 'deprecated'"))
    conn.commit()
    for sql in ("UPDATE application_versions SET note = 'x'", "DELETE FROM application_versions"):
        with pytest.raises(IntegrityError):
            conn.execute(text(sql))
        conn.rollback()


def test_workflow_and_child_runs_fit_the_check(conn: Connection) -> None:
    version = live_of(conn, "app_1").id
    workflow = {
        "id": "run_w",
        "agent": None,
        "version": version,
        "case_key": "C-1",
        "parent": None,
        "step": None,
    }
    conn.execute(text(RUN), workflow)
    child = workflow | {"id": "run_c", "agent": "agt_1", "parent": "run_w", "step": "code"}
    conn.execute(text(RUN), child)
    conn.commit()
    refused = [
        workflow | {"id": "run_x", "case_key": None},
        workflow | {"id": "run_x", "version": None},
        workflow | {"id": "run_x", "parent": "run_w", "step": "again"},
        child | {"id": "run_x", "step": None},
    ]
    for params in refused:
        with pytest.raises(IntegrityError):
            conn.execute(text(RUN), params)
        conn.rollback()
