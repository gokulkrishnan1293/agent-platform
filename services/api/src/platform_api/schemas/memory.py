"""Request bodies for memory and feedback (docs/12-api.md#memory)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Slug


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MemoryIn(Body):
    agent: Slug
    application: Slug | None = None
    """Write into this application's memory instead of the playground's."""
    kind: Literal["lesson", "fact"]
    text: str = Field(min_length=1, max_length=1000)
    keys: dict[str, str | int | float | bool] = Field(default_factory=dict)


class MemoryEdit(Body):
    text: str = Field(min_length=1, max_length=1000)


class ReviewIn(Body):
    note: str | None = Field(None, max_length=500)
    version: str | None = None
    """For `address`: the agent version that fixes it."""


class FeedbackIn(Body):
    output: dict[str, Any]
    """The corrected output, in the agent's output contract."""
