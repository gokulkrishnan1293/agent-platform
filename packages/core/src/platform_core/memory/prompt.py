"""The "What you've learned" section shown to agent steps that receive memory."""

from typing import Any

HEADER = "## What you've learned"
CITE = (
    "Earlier reviewed work in this task. Use it when it applies. "
    "For each output item you based on one of these, list its id in that item's memory_used."
)


def memory_section(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    lines = [f"- [{item['id']}] ({item['kind']}) {item['text']}" for item in items]
    return "\n".join(["", HEADER, CITE, *lines])
