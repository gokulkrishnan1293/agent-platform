"""A `tool_test` run: one tool call made from the Tools catalog, recorded like any run (docs/08)."""

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Run
from platform_db.repositories.runs.event_writer import EventWriter


@dataclass(frozen=True)
class ToolCallOutcome:
    duration_ms: int
    output: dict[str, Any] | None = None
    result_summary: str | None = None
    error: dict[str, Any] | None = None
    """`{code, message}` when the call failed."""
    logs: list[dict[str, Any]] = field(default_factory=list)
    """`{level, message, …}` written by the tool through its context."""


def start_tool_test(db: Session, name: str, version: str, args: dict[str, Any], user: str) -> EventWriter:
    run = Run(
        id=new_id(IdPrefix.RUN),
        tool_name=name,
        tool_version=version,
        mode="tool_test",
        memory_mode="off",
        input=args,
        status="running",
        created_by=user,
        started_at=func.now(),
    )
    db.add(run)
    db.flush()
    events = EventWriter(db, run.id)
    events.write("run_started", {"status": "running"})
    return events


def finish_tool_test(db: Session, events: EventWriter, outcome: ToolCallOutcome) -> Run:
    run = db.get_one(Run, events.run_id)
    for log in outcome.logs:
        events.write("log", log)
    call: dict[str, Any] = {"tool": run.tool_name, "version": run.tool_version, "called_by": "step"}
    call |= {"args": run.input, "status": "error" if outcome.error else "ok"}
    if outcome.error:
        call["error"] = outcome.error["message"]
    if outcome.result_summary:
        call["result_summary"] = outcome.result_summary
    events.write("tool_call", call | {"duration_ms": outcome.duration_ms}, outcome.duration_ms)
    usage = {"tokens_in": 0, "tokens_out": 0, "model_calls": 0, "tool_calls": 1}
    run.usage = usage | {"duration_ms": outcome.duration_ms}
    run.status = "failed" if outcome.error else "succeeded"
    run.output, run.error = outcome.output, outcome.error
    run.ended_at = func.now()  # type: ignore[assignment]
    events.write("run_finished", {"status": run.status, "usage": run.usage})
    db.flush()
    return run
