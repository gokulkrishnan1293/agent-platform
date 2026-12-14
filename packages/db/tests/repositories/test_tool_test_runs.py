import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from platform_core.definitions.runs import Run as RunContract
from platform_core.definitions.runs import RunEvent as EventContract
from platform_db.models import Run, RunEvent
from platform_db.repositories.runs import ToolCallOutcome, finish_tool_test, start_tool_test
from platform_db.repositories.tools import sync_tools

from .tool_defs import definition

pytestmark = pytest.mark.db


def test_records_run_and_gapless_events(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0")])
    events = start_tool_test(db, "read_page", "1.0.0", {"page": 2}, "local")
    logs = [{"level": "info", "message": "reading"}]
    outcome = ToolCallOutcome(duration_ms=7, output={"text": "hi"}, result_summary="1 page", logs=logs)
    run = finish_tool_test(db, events, outcome)
    db.commit()
    assert (run.status, run.output, run.usage["tool_calls"]) == ("succeeded", {"text": "hi"}, 1)
    rows = db.scalars(select(RunEvent).where(RunEvent.run_id == run.id).order_by(RunEvent.seq)).all()
    assert [(e.seq, e.kind) for e in rows] == [
        (1, "run_started"), (2, "log"), (3, "tool_call"), (4, "run_finished"),
    ]  # fmt: skip
    for event in rows:
        EventContract.model_validate({**_jsonable(event), "ts": event.ts.isoformat()})
    contract = {"id": run.id, "tool": {"name": "read_page", "version": "1.0.0"}, "mode": "tool_test"}
    contract |= {"memory_mode": "off", "status": "succeeded", "input": run.input, "usage": run.usage}
    RunContract.model_validate(contract)


def _jsonable(event: RunEvent) -> dict[str, object]:
    fields = ("id", "run_id", "seq", "kind", "data", "duration_ms")
    return {f: getattr(event, f) for f in fields if getattr(event, f) is not None}


def test_a_run_names_an_agent_or_a_tool_by_mode(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0")])
    db.commit()
    with pytest.raises(IntegrityError):
        db.execute(
            text(
                "INSERT INTO runs (id, mode, memory_mode, input, status, created_by) "
                "VALUES ('run_x', 'playground', 'off', '{}', 'queued', 'local')"
            )
        )
    db.rollback()
    assert db.scalar(select(Run.id)) is None
