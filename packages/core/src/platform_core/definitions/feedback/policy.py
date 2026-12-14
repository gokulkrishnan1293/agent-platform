"""How feedback for one pinned agent in an application is matched and compared."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common import CollectionCompare, Contract, ToolRef


class FeedbackPolicy(Contract):
    key: Literal["case_key"]
    window_days: Annotated[int, Field(ge=1)] = 30
    mapper: ToolRef | None = None
    partial: bool = False
    collections: dict[str, CollectionCompare]
