"""Request bodies for applications (docs/12-api.md#applications-and-feedback)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Semver, Slug
from platform_core.definitions.feedback import FeedbackPolicy


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ApplicationIn(Body):
    name: Slug
    description: str | None = Field(None, max_length=2000)


class ApplicationUpdate(Body):
    description: str | None = Field(None, max_length=2000)
    status: Literal["active", "paused"] | None = None


class LinkIn(Body):
    version: Semver
    memory_mode: Literal["on", "off"] = "on"
    feedback_policy: FeedbackPolicy | None = None
    """None keeps the agent-level comparison settings and a 30-day window."""


class ApplicationRunIn(Body):
    agent: Slug
    input: dict[str, Any]
    case_key: str = Field(min_length=1, max_length=200)
    """The consuming system's key for the case; its feedback finds the run by it."""
