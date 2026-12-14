"""A one-line summary of a tool's output for its `tool_call` event."""

from typing import Any

MAX_CHARS = 200


def _describe(value: Any) -> str:
    if isinstance(value, list):
        return f"{len(value)} items"
    if isinstance(value, str):
        return f"{len(value)} chars"
    return repr(value)


def summarize(output: dict[str, Any]) -> str:
    text = ", ".join(f"{key}: {_describe(value)}" for key, value in output.items())
    return text if len(text) <= MAX_CHARS else text[: MAX_CHARS - 1] + "…"
