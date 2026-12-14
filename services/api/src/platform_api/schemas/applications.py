"""Request bodies for applications (docs/12-api.md#applications-and-feedback)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Slug


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ApplicationIn(Body):
    name: Slug
    description: str | None = Field(None, max_length=2000)


class ApplicationRename(Body):
    name: Slug


class ApplicationUpdate(Body):
    description: str | None = Field(None, max_length=2000)
    status: Literal["active", "paused"] | None = None


class ApplicationRunIn(Body):
    input: dict[str, Any]
    case_key: str = Field(min_length=1, max_length=200)
    """The consuming system's key for the case; its feedback finds the run by it."""
