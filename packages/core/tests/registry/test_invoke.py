import asyncio
from pathlib import Path
from typing import Any

import pytest

from platform_core.registry import Deadline, ToolContext, ToolError, call_tool
from platform_core.storage import LocalObjectStore

from .fakes import REG


def _ctx(tmp_path: Path, seconds: float = 5, logs: list[Any] | None = None) -> ToolContext:
    sink = (lambda *event: logs.append(event)) if logs is not None else None
    extra = {"log_sink": sink} if sink else {}
    store = LocalObjectStore(tmp_path)
    return ToolContext(run_id=None, store=store, deadline=Deadline.after(seconds), **extra)


def _call(name: str, args: dict[str, Any], ctx: ToolContext) -> Any:
    registered = REG.get(name, REG_VERSIONS[name])
    assert registered is not None
    return asyncio.run(call_tool(registered, args, ctx))


REG_VERSIONS = {"echo": "1.2.0", "slow": "1.0.0", "boom": "1.0.0"}


def test_validates_input_runs_and_logs(tmp_path: Path) -> None:
    logs: list[Any] = []
    result = _call("echo", {"text": "ab", "times": 2}, _ctx(tmp_path, logs=logs))
    assert result.output == {"text": "abab"} and result.duration_ms >= 0
    assert logs == [("info", "echoing", {"times": 2})]


@pytest.mark.parametrize(
    ("name", "args", "code"),
    [
        ("echo", {"times": 2}, "invalid_input"),
        ("boom", {"text": "x", "times": 0}, "not_found"),
        ("boom", {"text": "x"}, "tool_failed"),
    ],
)
def test_failures_are_tool_errors(tmp_path: Path, name: str, args: dict[str, Any], code: str) -> None:
    with pytest.raises(ToolError) as caught:
        _call(name, args, _ctx(tmp_path))
    assert caught.value.code == code


def test_deadline_stops_the_call(tmp_path: Path) -> None:
    with pytest.raises(ToolError) as caught:
        _call("slow", {"text": "x"}, _ctx(tmp_path, seconds=0.05))
    assert caught.value.code == "tool_timeout"
