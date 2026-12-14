"""One element of an item collection in a run's output, tracked for feedback."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.common import Contract, Id


class RunItem(Contract):
    nullable = frozenset({"item_index"})

    item_id: Id
    collection: str
    index: Annotated[int, Field(ge=0)]
    producer_step: str
    item_index: int | None = None
    """for_each index of the producing step, if any."""
    memory_used: list[Id] | None = None
