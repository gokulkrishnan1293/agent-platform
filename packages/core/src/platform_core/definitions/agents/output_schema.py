"""The agent's output schema, with its `x-item-collections` extension checked."""

from typing import Annotated, Any

from pydantic import AfterValidator, Field, TypeAdapter

from platform_core.definitions.common import Comparator, Contract, JsonSchema

ITEM_COLLECTIONS_KEY = "x-item-collections"


class ItemCollection(Contract):
    """An array in the output whose elements are tracked one by one."""

    path: str
    """Dot path to the array in the output."""
    label: str | None = None
    """Field shown as the item's name in the UI."""
    match: Annotated[list[str], Field(min_length=1)] | None = None
    """Fields that pair an item with its counterpart in feedback. Default: [label]."""
    compare: dict[str, Comparator] | None = None
    """Fields whose difference counts in feedback. Default: every other field, normalised."""


_COLLECTIONS = TypeAdapter(dict[str, ItemCollection])


def item_collections(schema: JsonSchema) -> dict[str, ItemCollection]:
    """The item collections an output schema declares (none if it declares none)."""
    return _COLLECTIONS.validate_python(schema.get(ITEM_COLLECTIONS_KEY, {}))


def _check(schema: dict[str, Any]) -> dict[str, Any]:
    item_collections(schema)
    return schema


OutputSchema = Annotated[JsonSchema, AfterValidator(_check)]
