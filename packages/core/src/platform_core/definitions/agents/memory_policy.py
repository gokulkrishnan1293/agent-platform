"""How an agent uses memory: recall keys, search terms, episodes, promotion and the memory tools."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.agents.memory_tools import RecallTool, RememberTool
from platform_core.definitions.common import Contract, Reference


class MemoryPolicy(Contract):
    keys: dict[str, Reference] | None = None
    """Task keys that filter recall, each taken from the input or a step."""
    search_from: list[Reference] | None = None
    max_items: Annotated[int, Field(ge=0)] = 8
    write_episodes: bool = True
    promote_after: Annotated[int, Field(ge=1)] = 3
    demote_margin: Annotated[int, Field(ge=1)] = 2
    auto_activate: bool = False
    recall_tool: RecallTool | None = None
    remember_tool: RememberTool | None = None
