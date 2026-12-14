"""One child run of a workflow run, as the workflow run lists it."""

from typing import Literal

from platform_core.definitions.common import Contract, Id, Slug


class RunChild(Contract):
    nullable = frozenset({"item_index"})

    step_id: str
    item_index: int | None = None
    """The element's position, for a child of a for_each step."""
    run_id: Id
    agent: Slug
    status: Literal["queued", "running", "succeeded", "failed", "cancelled"]
