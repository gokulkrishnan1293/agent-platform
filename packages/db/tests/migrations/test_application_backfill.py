"""Migration 0007's backfill: pinned agents become a live 0.1.0 workflow, one agent step each."""

import pytest
from sqlalchemy import Connection, text

from .app_versions_seed import CODER, POLICY, conn, draft_of, live_of

pytestmark = pytest.mark.db
__all__ = ["conn"]


def test_one_pinned_agent_becomes_a_one_step_workflow(conn: Connection) -> None:
    live = live_of(conn, "app_1")
    step = {
        "id": "sample_coder",
        "type": "agent",
        "agent": {"name": "sample.coder", "version": "1.2.0"},
        "after": [],
        "inputs": {"pages": "$input.pages"},
        "memory_mode": "off",
        "feedback_policy": POLICY,
    }
    expected = {"name": "claims", "version": "0.1.0", "description": "Claims", **CODER, "steps": [step]}
    assert live.version == "0.1.0" and live.definition == expected
    assert draft_of(conn, "app_1") == expected | {"version": "draft"}


def test_several_agents_run_in_parallel_and_an_application_without_any_has_only_adraft_of(
    conn: Connection,
) -> None:
    both = live_of(conn, "app_3").definition
    assert [(s["id"], s["after"]) for s in both["steps"]] == [("reader", []), ("sample_coder", [])]
    assert set(both["input_schema"]["required"]) == {"document", "pages"}
    assert both["output"] == {"reader": "$steps.reader", "sample_coder": "$steps.sample_coder"}
    assert both["output_schema"]["properties"]["sample_coder"] == CODER["output_schema"]
    assert conn.execute(text("SELECT live_version_id FROM applications WHERE id = 'app_2'")).scalar() is None
    assert draft_of(conn, "app_2")["steps"] == []
