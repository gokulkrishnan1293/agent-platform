"""Task keys and search terms of a run, taken from its input by the memory policy."""

from typing import Any

from platform_core.definitions.agents import MemoryPolicy
from platform_core.evaluation.paths import MISSING, at

Scalar = str | int | float | bool


def from_input(value: dict[str, Any], ref: str) -> Any:
    """`$input.a.b` resolved against the input; MISSING for other roots (steps have not run yet)."""
    root, _, path = ref.partition(".")
    if root != "$input":
        return MISSING
    return at(value, path) if path else value


def task_keys(policy: MemoryPolicy | None, value: dict[str, Any]) -> dict[str, Scalar]:
    keys: dict[str, Scalar] = {}
    for name, ref in ((policy.keys if policy else None) or {}).items():
        found = from_input(value, ref)
        if isinstance(found, str | int | float | bool):
            keys[name] = found
    return keys


def _flatten(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [t for v in value.values() for t in _flatten(v)]
    if isinstance(value, list):
        return [t for v in value for t in _flatten(v)]
    if isinstance(value, str | int | float) and not isinstance(value, bool):
        return [str(value)]
    return []


def search_terms(policy: MemoryPolicy | None, value: dict[str, Any], limit: int = 50) -> list[str]:
    terms: list[str] = []
    for ref in (policy.search_from if policy else None) or []:
        found = from_input(value, ref)
        if found is not MISSING:
            terms.extend(t.strip() for t in _flatten(found) if t.strip() and len(t) <= 200)
    return list(dict.fromkeys(terms))[:limit]
