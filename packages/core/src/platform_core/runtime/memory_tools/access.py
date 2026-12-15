"""What the worker gives the runtime so agent steps can use the memory tools; `core` stays free of storage."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from platform_core.definitions.agents import RecallTool, RememberTool

Search = Callable[[str, list[str], list[str]], Awaitable[list[dict[str, Any]]]]
"""(query, kinds, ids to skip) → ranked items: id, kind, text, status, case_count, score."""

Save = Callable[[str, str, str | None, str], Awaitable[dict[str, Any]]]
"""(text, kind, same_as, step id) → result, reason, memory_id, kind, text, matched_by, similarity."""


@dataclass(frozen=True)
class MemoryAccess:
    """One run's memory tools. A tool whose callable is None is not offered."""

    scope: str
    search: Search | None
    save: Save | None
    recall_tool: RecallTool
    remember_tool: RememberTool

    @property
    def offered(self) -> bool:
        return self.search is not None or self.save is not None
