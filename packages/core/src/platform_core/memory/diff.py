"""Diffing a run's output against the final answer, one outcome per item (stage 2, step 3)."""

from dataclasses import dataclass, field
from typing import Any

from platform_core.evaluation.comparators import External, compare
from platform_core.evaluation.pairing import pair
from platform_core.evaluation.paths import at
from platform_core.memory.settings import CollectionSettings


@dataclass
class Outcome:
    collection: str
    outcome: str
    """confirmed | corrected | extra | missed"""
    index: int | None = None
    """Position of the agent's item in its collection (None for missed)."""
    changed_fields: list[str] = field(default_factory=list)
    agent_value: dict[str, Any] | None = None
    final_value: dict[str, Any] | None = None


def _items(value: Any, path: str) -> list[Any]:
    found = at(value, path)
    return found if isinstance(found, list) else []


async def diff_output(
    output: dict[str, Any],
    final: dict[str, Any],
    settings: dict[str, CollectionSettings],
    external: External,
    partial: bool = False,
) -> list[Outcome]:
    """With `partial`, only collections present in the final answer count and nothing is missed or extra."""
    outcomes: list[Outcome] = []
    for name, spec in settings.items():
        if partial and not isinstance(at(final, spec.path), list):
            continue
        mine, theirs = _items(output, spec.path), _items(final, spec.path)
        pairing = pair(theirs, mine, spec.match)
        for i, j in pairing.pairs:
            got, want = mine[j], theirs[i]
            changed = []
            for key, comparator in spec.fields(got, want).items():
                expected = want.get(key) if isinstance(want, dict) else None
                actual = got.get(key) if isinstance(got, dict) else None
                if (await compare(comparator, expected, actual, external)).score < 1:
                    changed.append(key)
            kind = "corrected" if changed else "confirmed"
            outcomes.append(Outcome(name, kind, j, changed, got, want))
        if not partial:
            outcomes.extend(Outcome(name, "extra", j, agent_value=mine[j]) for j in pairing.extra)
            outcomes.extend(Outcome(name, "missed", final_value=theirs[i]) for i in pairing.missed)
    return outcomes
