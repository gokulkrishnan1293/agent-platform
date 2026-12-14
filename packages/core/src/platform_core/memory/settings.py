"""Comparison settings per item collection: the agent's default, replaced by an application's policy."""

from dataclasses import dataclass

from platform_core.definitions.agents.output_schema import ItemCollection
from platform_core.definitions.common import CollectionCompare, Comparator

NEVER_COMPARED = frozenset({"item_id", "memory_used"})


@dataclass(frozen=True)
class CollectionSettings:
    path: str
    match: list[str] | None
    """None pairs whole items (a collection with neither `match` nor `label`)."""
    compare: dict[str, Comparator] | None
    """None compares every other field `normalised`."""
    producer_step: str | None = None

    def fields(self, *items: dict[str, object] | None) -> dict[str, Comparator]:
        if self.compare is not None:
            return {k: v for k, v in self.compare.items() if k not in NEVER_COMPARED}
        skip = NEVER_COMPARED | set(self.match or [])
        keys = sorted({k for item in items if item for k in item} - skip)
        return dict.fromkeys(keys, "normalised")


def effective_settings(
    collections: dict[str, ItemCollection], override: dict[str, CollectionCompare] | None = None
) -> dict[str, CollectionSettings]:
    result = {}
    for name, spec in collections.items():
        own = (override or {}).get(name)
        if own is not None:
            result[name] = CollectionSettings(spec.path, own.match, own.compare, own.producer_step)
            continue
        match = spec.match or ([spec.label] if spec.label else None)
        result[name] = CollectionSettings(spec.path, match, spec.compare)
    return result
