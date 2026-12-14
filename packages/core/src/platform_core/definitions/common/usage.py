"""Token, call and cost totals for a run, a step or an episode."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.common.base import Contract

Count = Annotated[int, Field(ge=0)]


class Usage(Contract):
    nullable = frozenset({"cost_usd"})

    tokens_in: Count | None = None
    tokens_out: Count | None = None
    model_calls: Count | None = None
    tool_calls: Count | None = None
    duration_ms: Count | None = None
    cost_usd: Annotated[float, Field(ge=0)] | None = None
    """Sum of the costs the proxy reported; null when it reported none."""
