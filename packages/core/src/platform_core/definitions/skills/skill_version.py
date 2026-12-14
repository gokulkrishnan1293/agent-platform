"""One version of a skill: markdown the agent step's model is given (skill-version.schema.json)."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common import Contract, Sha256, Slug, Timestamp


class SkillVersion(Contract):
    skill: Slug
    version: Annotated[int, Field(ge=1)]
    status: Literal["draft", "published"]
    body: Annotated[str, Field(min_length=1)]
    """Markdown."""
    sha256: Sha256
    note: str | None = None
    """What changed and why."""
    created_by: str | None = None
    created_at: Timestamp | None = None
    published_at: Timestamp | None = None
