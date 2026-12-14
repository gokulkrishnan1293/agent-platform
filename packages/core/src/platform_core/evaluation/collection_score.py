"""Scoring one item collection: precision, recall and F1 of the pairing, accuracy of matched fields."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.definitions.common import CollectionCompare
from platform_core.evaluation.comparators import External, compare
from platform_core.evaluation.pairing import pair


@dataclass
class CollectionResult:
    metrics: dict[str, float]
    diff: list[dict[str, Any]] = field(default_factory=list)


def _ratio(hits: int, total: int, other: int) -> float:
    if total:
        return hits / total
    return 1.0 if not other else 0.0


async def score_collection(
    name: str,
    path: str,
    expected: list[Any],
    actual: list[Any],
    spec: CollectionCompare | None,
    external: External,
) -> CollectionResult:
    pairing = pair(expected, actual, spec.match if spec else None)
    hits = len(pairing.pairs)
    precision = _ratio(hits, len(actual), len(expected))
    recall = _ratio(hits, len(expected), len(actual))
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    result = CollectionResult({})
    for i in pairing.missed:
        result.diff.append(dict(path=f"{path}[{i}]", kind="missed", expected=expected[i], reason="not found"))
    for j in pairing.extra:
        result.diff.append(dict(path=f"{path}[{j}]", kind="extra", actual=actual[j], reason="not expected"))
    scores = []
    for i, j in pairing.pairs:
        want, got = expected[i], actual[j]
        for key, comparator in ((spec.compare or {}) if spec else {}).items():
            if not isinstance(want, dict) or key not in want:
                continue
            value = got.get(key) if isinstance(got, dict) else None
            verdict = await compare(comparator, want[key], value, external)
            scores.append(verdict.score)
            if verdict.score < 1:
                diff = dict(path=f"{path}[{j}].{key}", kind="changed", expected=want[key], actual=value)
                result.diff.append(diff | {"reason": verdict.reason})
    accuracy = sum(scores) / len(scores) if scores else (1.0 if hits or not expected else 0.0)
    result.metrics = {
        f"precision.{name}": precision,
        f"recall.{name}": recall,
        f"f1.{name}": f1,
        f"accuracy.{name}": accuracy,
    }
    return result
