"""The templated texts of corrections and promoted lessons (docs/06-memory.md, Promotion)."""

import json
from typing import Any

LIMIT = 120


def show(value: Any) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    return text if len(text) <= LIMIT else text[: LIMIT - 1] + "…"


def describe(matched: dict[str, Any]) -> str:
    return ", ".join(f"{k}={show(v)}" for k, v in matched.items()) or "an item"


def correction_text(
    collection: str, outcome: str, matched: dict[str, Any], agent: dict[str, Any], final: dict[str, Any]
) -> str:
    what = describe(matched)
    if outcome == "extra":
        return f"For {collection}, you returned {what} for a similar case; reviewers removed it."
    if outcome == "missed":
        return f"For {collection}, {what} was missing for a similar case; reviewers added it."
    changes = "; ".join(
        f"{k}: you returned {show(agent.get(k))}, reviewed {show(v)}" for k, v in final.items()
    )
    return f"For {collection} with {what} in a similar case: {changes}."


def lesson_text(
    collection: str, outcome: str, matched: dict[str, Any], changes: dict[str, tuple[Any, Any]], cases: int
) -> str:
    """`changes` holds, per changed field, the most common (agent value, final value) pair of the group."""
    what = describe(matched)
    if outcome == "extra":
        return f"For {collection}, {what} was returned but removed by reviewers in {cases} cases."
    if outcome == "missed":
        return f"For {collection}, {what} was missing and added by reviewers in {cases} cases."
    parts = "; ".join(f"{k} from {show(a)} to {show(b)}" for k, (a, b) in changes.items())
    return f"For {collection} with {what}: reviewers changed {parts} in {cases} cases."
