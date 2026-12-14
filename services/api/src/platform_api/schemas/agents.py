"""Request and response models for /agents and their versions (docs/12-api.md#registry)."""

from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field

from platform_core.definitions.common import Slug


class AgentCreate(BaseModel):
    name: Slug
    description: Annotated[str, Field(max_length=500)] = ""


class AgentRename(BaseModel):
    name: Slug


class AgentOut(BaseModel):
    name: str
    description: str
    owner: str
    created_at: datetime
    latest_version: str | None
    versions: int
    draft_updated_at: datetime | None
    draft_errors: int
    activity: dict
    steps: int
    """Steps in the draft."""
    to_review: int = 0
    """Candidate memory items waiting for a reviewer."""


class AgentVersionSummary(BaseModel):
    version: str
    status: Literal["published", "deprecated"]
    note: str | None
    definition_hash: str
    published_by: str
    published_at: datetime
    gate_eval_run_id: str | None = None
    """The eval run that met the gate; null when published ungated."""


class PinnedBy(BaseModel):
    name: str
    """The application."""
    version: str
    memory_mode: str


class AgentDetail(AgentOut):
    step_counts: dict[str, int]
    published: list[AgentVersionSummary]
    """Newest first."""
    applications: list[PinnedBy] = []
    """Applications linking this agent and the version each pins."""


class AgentVersionOut(AgentVersionSummary):
    definition: dict[str, Any]
