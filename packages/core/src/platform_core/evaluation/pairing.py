"""Pairing expected and actual items of a collection by their `match` fields."""

import json
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Pairing:
    pairs: list[tuple[int, int]] = field(default_factory=list)
    """(expected index, actual index)."""
    missed: list[int] = field(default_factory=list)
    extra: list[int] = field(default_factory=list)


def _key(item: Any, match: list[str] | None) -> str:
    if match is None or not isinstance(item, dict):
        return json.dumps(item, sort_keys=True)
    return json.dumps([item.get(name) for name in match], sort_keys=True)


def pair(expected: list[Any], actual: list[Any], match: list[str] | None) -> Pairing:
    """`match` None pairs whole items. Duplicates pair in order."""
    waiting: dict[str, list[int]] = defaultdict(list)
    for i, item in enumerate(actual):
        waiting[_key(item, match)].append(i)
    result = Pairing()
    for i, item in enumerate(expected):
        candidates = waiting.get(_key(item, match))
        if candidates:
            result.pairs.append((i, candidates.pop(0)))
        else:
            result.missed.append(i)
    result.extra = sorted(j for rest in waiting.values() for j in rest)
    return result
