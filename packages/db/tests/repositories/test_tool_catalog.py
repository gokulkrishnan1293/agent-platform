import pytest
from sqlalchemy.orm import Session

from platform_db.repositories.runs import ToolCallOutcome, finish_tool_test, start_tool_test
from platform_db.repositories.tools import list_catalog, recent_calls, sync_tools, tool_versions

from .tool_defs import definition

pytestmark = pytest.mark.db


def _call(db: Session, version: str, error: bool = False, ms: int = 10) -> str:
    events = start_tool_test(db, "read_page", version, {"page": 1}, "local")
    failure = {"code": "not_found", "message": "no page"} if error else None
    outcome = ToolCallOutcome(duration_ms=ms, output=None if error else {"text": "x"}, error=failure)
    return finish_tool_test(db, events, outcome).id


def test_catalog_groups_versions_and_counts_calls(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0"), definition("read_page", "2.0.0")])
    sync_tools(db, [definition("read_page", "1.0.0"), definition("read_page", "1.10.0")])
    for ms in (10, 20, 30):
        _call(db, "1.10.0", ms=ms)
    _call(db, "1.0.0", error=True, ms=40)
    db.commit()
    [row] = list_catalog(db)
    assert row.versions == ["1.0.0", "1.10.0", "2.0.0"]
    assert row.latest_version == "1.10.0", "2.0.0 is missing from code"
    assert row.metrics.calls_7d == 4 and row.metrics.error_rate == 0.25
    assert row.metrics.p50_ms == 25 and not row.metrics.degraded


def test_degraded_when_errors_pile_up_in_the_last_hour(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0")])
    for _ in range(5):
        _call(db, "1.0.0", error=True)
    db.commit()
    assert list_catalog(db)[0].metrics.degraded


def test_detail_lists_versions_newest_first_and_recent_calls(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0"), definition("read_page", "1.2.0")])
    run_id = _call(db, "1.2.0", error=True)
    db.commit()
    assert [v.tool.version for v in tool_versions(db, "read_page")] == ["1.2.0", "1.0.0"]
    assert tool_versions(db, "nope") == []
    [call] = recent_calls(db, "read_page")
    assert (call.run_id, call.mode, call.status, call.error) == (run_id, "tool_test", "error", "no page")
