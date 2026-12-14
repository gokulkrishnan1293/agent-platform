"""`memory_used` citations: offered on the items a step produces, then moved out of the run output."""

import copy
from typing import Any

from platform_core.definitions.agents.output_schema import ItemCollection
from platform_core.evaluation.paths import at

MEMORY_USED = {"type": "array", "items": {"type": "string"}, "description": "Ids of memory items relied on."}


def _array_items(schema: dict[str, Any], path: str) -> dict[str, Any] | None:
    node: Any = schema
    for key in path.split("."):
        node = node.get("properties", {}).get(key) if isinstance(node, dict) else None
    items = node.get("items") if isinstance(node, dict) and node.get("type") == "array" else None
    return items if isinstance(items, dict) and items.get("type", "object") == "object" else None


def with_citations(schema: dict[str, Any], collections: dict[str, ItemCollection]) -> dict[str, Any]:
    """A copy of a step's output schema whose collection items accept an optional `memory_used`."""
    result = copy.deepcopy(schema)
    for spec in collections.values():
        items = _array_items(result, spec.path)
        if items is not None:
            items.setdefault("properties", {})["memory_used"] = MEMORY_USED
    return result


def take_citations(
    output: Any, collections: dict[str, ItemCollection]
) -> tuple[Any, dict[str, list[list[str]]]]:
    """The output without `memory_used`, and the ids cited per collection item, in order."""
    result = copy.deepcopy(output)
    cited: dict[str, list[list[str]]] = {}
    for name, spec in collections.items():
        values = at(result, spec.path)
        if not isinstance(values, list):
            continue
        cited[name] = []
        for value in values:
            used = value.pop("memory_used", []) if isinstance(value, dict) else []
            cited[name].append([str(x) for x in used] if isinstance(used, list) else [])
    return result, cited
