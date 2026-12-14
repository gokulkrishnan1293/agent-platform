"""Scoring one case: every item collection and every field the expected output names."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.definitions.agents.output_schema import ItemCollection
from platform_core.definitions.common import Comparator, ComparatorOptions
from platform_core.definitions.evals import EvalScoring
from platform_core.evaluation.collection_score import score_collection
from platform_core.evaluation.comparators import External, Verdict, compare
from platform_core.evaluation.paths import MISSING, at


async def _failed(name: str, options: ComparatorOptions, expected: Any, actual: Any) -> Verdict:
    return Verdict(0.0, "no output")


@dataclass
class CaseScore:
    metrics: dict[str, float] = field(default_factory=dict)
    diff: list[dict[str, Any]] = field(default_factory=list)

    @property
    def score(self) -> float:
        parts = [v for k, v in self.metrics.items() if k.startswith(("f1.", "field."))]
        return sum(parts) / len(parts) if parts else 1.0

    @property
    def passed(self) -> bool:
        return not self.diff


def _fields(expected: dict[str, Any], scoring: EvalScoring, roots: set[str]) -> dict[str, Comparator]:
    fields: dict[str, Comparator] = {key: "exact" for key in expected if key not in roots}
    fields.update(scoring.fields or {})
    return fields


async def score_case(
    expected: dict[str, Any],
    actual: dict[str, Any] | None,
    scoring: EvalScoring,
    collections: dict[str, ItemCollection],
    external: External,
) -> CaseScore:
    """`actual` is None when the case's run failed: everything it would have scored is 0."""
    failed = actual is None
    if actual is None:
        actual, external = {}, _failed
    result = CaseScore()
    roots = {spec.path.split(".")[0] for spec in collections.values()}
    for name, spec in collections.items():
        want = at(expected, spec.path)
        if not isinstance(want, list):
            continue
        got = at(actual, spec.path)
        scored = await score_collection(
            name,
            spec.path,
            want,
            got if isinstance(got, list) else [],
            (scoring.collections or {}).get(name),
            external,
        )
        result.metrics.update(scored.metrics)
        result.diff.extend(scored.diff)
    for path, comparator in _fields(expected, scoring, roots).items():
        want = at(expected, path)
        if want is MISSING:
            continue
        got = at(actual, path)
        verdict = await compare(comparator, want, None if got is MISSING else got, external)
        result.metrics[f"field.{path}"] = verdict.score
        if verdict.score < 1:
            result.diff.append(
                dict(path=path, kind="changed", expected=want, actual=None if got is MISSING else got)
                | {"reason": verdict.reason}
            )
    if failed:
        result.metrics = {key: 0.0 for key in result.metrics}
        result.diff = [dict(path="", kind="failed", reason="the run did not produce an output")]
    return result
