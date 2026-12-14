"""Where a memory item lives: an agent's playground, or one application's use of the agent."""

from typing import Literal

from pydantic import model_validator

from platform_core.definitions.common import Contract, Id, Slug


class MemoryScope(Contract):
    kind: Literal["playground", "application"]
    agent: Slug
    application_id: Id | None = None

    @model_validator(mode="after")
    def _application_needs_id(self) -> "MemoryScope":
        if self.kind == "application" and self.application_id is None:
            raise ValueError("an application scope needs application_id")
        return self
