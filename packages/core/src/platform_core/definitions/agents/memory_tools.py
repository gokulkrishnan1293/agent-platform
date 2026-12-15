"""The memory tools an agent step may be offered: `recall_memory` and `remember` (docs/06-memory.md)."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.common import Contract


class RecallTool(Contract):
    """The agent searches its memory scope mid-task."""

    enabled: bool = False
    max_calls: Annotated[int, Field(ge=1, le=20)] = 3
    """Per step, per for_each element."""
    max_items: Annotated[int, Field(ge=1, le=20)] = 5
    include_candidates: bool = False
    """Also return candidate lessons and facts, labelled unverified."""


class RememberTool(Contract):
    """The agent writes lessons and facts, deduplicated within the scope."""

    enabled: bool = False
    max_writes: Annotated[int, Field(ge=1, le=10)] = 2
    """Per step, per for_each element."""
    similarity: Annotated[float, Field(gt=0, le=1)] = 0.6
    """pg_trgm similarity at which a text counts as an existing item."""
    activate_after: Annotated[int, Field(ge=0)] = 3
    """Distinct cases that activate an agent-written candidate; 0 means only a reviewer activates."""
