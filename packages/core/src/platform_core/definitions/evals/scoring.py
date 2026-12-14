"""How an eval set scores outputs against expected answers."""

from platform_core.definitions.common import CollectionCompare, Comparator, Contract


class EvalScoring(Contract):
    collections: dict[str, CollectionCompare] | None = None
    fields: dict[str, Comparator] | None = None
