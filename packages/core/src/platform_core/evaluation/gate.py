"""Checking an eval run's summary against an agent's `eval_gate`."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.definitions.agents.eval_gate import EvalGate

TOLERANCE = 1e-9


@dataclass(frozen=True)
class GateRow:
    metric: str
    value: float | None
    minimum: float | None
    baseline: float | None
    passed: bool


@dataclass(frozen=True)
class GateCheck:
    passed: bool
    rows: list[GateRow] = field(default_factory=list)


def check_gate(gate: EvalGate, summary: dict[str, Any], baseline: dict[str, Any] | None) -> GateCheck:
    """`summary` and `baseline` are eval run summaries; baseline is the latest published version's, if any."""
    minimums = gate.min or {}
    names = list(minimums) or ["score"]
    use_baseline = gate.no_worse_than_published and baseline is not None
    rows = []
    for name in names:
        value = summary.get("metrics", {}).get(name)
        minimum = minimums.get(name)
        before = baseline.get("metrics", {}).get(name) if use_baseline and baseline else None
        passed = value is not None
        if passed and minimum is not None:
            passed = value + TOLERANCE >= minimum
        if passed and before is not None:
            passed = value + TOLERANCE >= before
        rows.append(GateRow(name, value, minimum, before, passed))
    return GateCheck(all(r.passed for r in rows), rows)
