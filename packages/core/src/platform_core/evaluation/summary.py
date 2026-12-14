"""An eval run's summary: the mean of each metric over its cases, pass rate, failures and usage."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CaseOutcome:
    metrics: dict[str, float]
    score: float
    passed: bool
    run_succeeded: bool
    usage: dict[str, Any] | None


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def summarize(cases: list[CaseOutcome]) -> dict[str, Any]:
    by_metric: dict[str, list[float]] = {}
    for case in cases:
        for name, value in case.metrics.items():
            by_metric.setdefault(name, []).append(value)
    metrics = {name: _mean(values) for name, values in sorted(by_metric.items())}
    metrics["score"] = _mean([c.score for c in cases])
    usage = [c.usage or {} for c in cases]
    return {
        "cases": len(cases),
        "metrics": metrics,
        "pass_rate": _mean([1.0 if c.passed else 0.0 for c in cases]),
        "failures": sum(not c.run_succeeded for c in cases),
        "tokens": _mean([u.get("tokens_in", 0) + u.get("tokens_out", 0) for u in usage]),
        "tool_calls": _mean([u.get("tool_calls", 0) for u in usage]),
        "duration_ms": _mean([u.get("duration_ms", 0) for u in usage]),
    }
