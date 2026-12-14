"""What application validation needs from the registry: tools, and the agent versions a draft pins."""

from dataclasses import dataclass
from typing import Any, Protocol

from platform_core.authoring.validation import DraftCatalog


@dataclass(frozen=True)
class AgentVersionInfo:
    name: str
    version: str
    status: str
    """`published` or `deprecated`."""
    definition: dict[str, Any]
    """The version's agent definition: its contracts, steps and item collections."""


class ApplicationCatalog(DraftCatalog, Protocol):
    def agent_version(self, name: str, version: str) -> AgentVersionInfo | None:
        """The exact version of an agent, or None when the agent or the version doesn't exist."""
