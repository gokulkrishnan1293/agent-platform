"""Comparators: each turns (expected, actual) into a score from 0 to 1 and a reason."""

import json
from collections import Counter
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from platform_core.definitions.common import Comparator, ComparatorOptions
from platform_core.evaluation.normalise import fold_value


@dataclass(frozen=True)
class Verdict:
    score: float
    reason: str = ""


External = Callable[[str, ComparatorOptions, Any, Any], Awaitable[Verdict]]
"""Runs `judge` and `tool:<name>@<major>`: (name, options, expected, actual) → verdict."""


def comparator_name(spec: Comparator) -> tuple[str, ComparatorOptions]:
    if isinstance(spec, ComparatorOptions):
        return spec.comparator, spec
    return str(spec), ComparatorOptions(comparator=str(spec))


def _key(value: Any) -> str:
    return json.dumps(value, sort_keys=True)


def _equal(expected: Any, actual: Any, reason: str) -> Verdict:
    return Verdict(1.0) if _key(expected) == _key(actual) else Verdict(0.0, reason)


def _set(expected: Any, actual: Any) -> Verdict:
    if not isinstance(expected, list) or not isinstance(actual, list):
        return _equal(expected, actual, "not a list")
    want, got = Counter(map(_key, expected)), Counter(map(_key, actual))
    union = sum((want | got).values())
    score = sum((want & got).values()) / union if union else 1.0
    return Verdict(score, "" if score == 1 else f"{union - sum((want & got).values())} elements differ")


def _number(expected: Any, actual: Any, options: ComparatorOptions) -> Verdict:
    if not all(isinstance(v, int | float) and not isinstance(v, bool) for v in (expected, actual)):
        return _equal(expected, actual, "not a number")
    gap = abs(expected - actual)
    allowed = max(options.abs_tolerance or 0.0, (options.rel_tolerance or 0.0) * abs(expected))
    return Verdict(1.0) if gap <= allowed else Verdict(0.0, f"off by {gap:g} (allowed {allowed:g})")


async def compare(spec: Comparator, expected: Any, actual: Any, external: External) -> Verdict:
    name, options = comparator_name(spec)
    if name == "exact":
        return _equal(expected, actual, f"expected {_key(expected)}, got {_key(actual)}")
    if name == "normalised":
        return _equal(
            fold_value(expected), fold_value(actual), f"expected {_key(expected)}, got {_key(actual)}"
        )
    if name == "set":
        return _set(expected, actual)
    if name == "number":
        return _number(expected, actual, options)
    if name == "judge" or name.startswith("tool:"):
        verdict = await external(name, options, expected, actual)
        return Verdict(min(max(verdict.score, 0.0), 1.0), verdict.reason)
    raise ValueError(f"Unknown comparator {name}")
