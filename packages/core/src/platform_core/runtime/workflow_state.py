"""Workflow run state. Parallel steps write in the same superstep, so step outputs and fan-out parts merge."""

import operator
from typing import Annotated, Any, TypedDict

from platform_core.runtime.state import Part


def merge(left: dict[str, Any] | None, right: dict[str, Any] | None) -> dict[str, Any]:
    """Union of two dicts; a key set to None is removed (how a fan-out clears its parts)."""
    merged = {**(left or {}), **(right or {})}
    return {key: value for key, value in merged.items() if value is not None}


def merge_parts(
    left: dict[str, list[Part]] | None, right: dict[str, list[Part] | None] | None
) -> dict[str, Any]:
    """Per step, the parts of its fan-out so far; None clears a step's parts once it has joined them."""
    merged: dict[str, list[Part]] = dict(left or {})
    for step, parts in (right or {}).items():
        if parts is None:
            merged.pop(step, None)
        else:
            merged[step] = merged.get(step, []) + parts
    return merged


class WorkflowState(TypedDict, total=False):
    input: dict[str, Any]
    steps: Annotated[dict[str, Any], merge]
    parts: Annotated[dict[str, list[Part]], merge_parts]
    errors: Annotated[list[dict[str, Any]], operator.add]
    output: Any
