"""Request and response models for an application's draft, publishing and versions (docs/12-api.md)."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel

from platform_api.schemas.agent_drafts import ProblemOut, ValidationOut


class ApplicationDraftOut(BaseModel):
    application: str
    definition: dict[str, Any]
    definition_hash: str
    updated_by: str
    updated_at: datetime
    validation: ValidationOut


class ApplicationChangesOut(BaseModel):
    live_version: str | None
    proposed_version: str
    same_as_live: bool
    breaking: list[str]
    steps_added: list[str]
    steps_removed: list[str]
    agents: list[str]
    tools_added: list[str]
    tools_removed: list[str]
    blocking: list[ProblemOut]
    """What stops publishing at the proposed version; empty when it can go ahead."""


class ApplicationPublishIn(BaseModel):
    version: str
    note: str | None = None
    ungated: bool = False
    """Must be true: applications have no eval gate yet, and publishing ungated is confirmed."""
    make_live: bool = True


class ApplicationVersionSummary(BaseModel):
    version: str
    status: Literal["published", "deprecated"]
    note: str | None
    definition_hash: str
    published_by: str
    published_at: datetime
    live: bool


class ApplicationVersionOut(ApplicationVersionSummary):
    definition: dict[str, Any]
