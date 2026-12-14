"""Request body for copying an agent or an application (docs/12-api.md)."""

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Slug


class CopyIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Slug
    description: str | None = Field(None, max_length=500)
    """Omitted: the source's description."""
