"""Dot paths into JSON outputs."""

from typing import Any

MISSING = object()


def at(value: Any, path: str) -> Any:
    """The value at `path`, or MISSING when any part of it is absent."""
    for key in path.split("."):
        if not isinstance(value, dict) or key not in value:
            return MISSING
        value = value[key]
    return value
