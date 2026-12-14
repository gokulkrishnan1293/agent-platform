"""Run a tool once and record it as a `tool_test` run: run_started, log…, tool_call, run_finished."""

import json
import time
from dataclasses import dataclass
from typing import Any

from anyio.from_thread import run as run_in_loop
from sqlalchemy.orm import Session

from platform_api.tool_tests.summary import summarize
from platform_core.registry import Deadline, RegisteredTool, ToolContext, ToolError, ToolResult, call_tool
from platform_core.storage import ObjectStore
from platform_db.repositories.runs import ToolCallOutcome, finish_tool_test, start_tool_test


@dataclass(frozen=True)
class TryResult:
    run_id: str
    status: str
    output: dict[str, Any] | None
    error: dict[str, Any] | None
    duration_ms: int


def _call(tool: RegisteredTool, args: dict[str, Any], ctx: ToolContext) -> ToolResult:
    """Called from a sync route (a worker thread): run the async call on the app's event loop."""
    result: ToolResult = run_in_loop(call_tool, tool, args, ctx)
    return result


def run_tool_test(
    db: Session, store: ObjectStore, tool: RegisteredTool, args: dict[str, Any], user: str
) -> TryResult:
    events = start_tool_test(db, tool.name, tool.version, args, user)
    db.commit()
    logs: list[dict[str, Any]] = []
    ctx = ToolContext(
        run_id=events.run_id,
        store=store,
        deadline=Deadline.after(tool.timeout_s),
        log_sink=lambda level, message, data: logs.append({"level": level, "message": message} | data),
    )
    started = time.monotonic()
    try:
        result = _call(tool, args, ctx)
        outcome = ToolCallOutcome(result.duration_ms, result.output, summarize(result.output), logs=logs)
    except ToolError as error:
        failure: dict[str, Any] = {"code": error.code, "message": error.message}
        if error.details is not None:
            failure["details"] = json.loads(json.dumps(error.details, default=str))
        elapsed = int((time.monotonic() - started) * 1000)
        outcome = ToolCallOutcome(duration_ms=elapsed, error=failure, logs=logs)
    run = finish_tool_test(db, events, outcome)
    result = TryResult(run.id, run.status, run.output, run.error, outcome.duration_ms)
    db.commit()
    return result
