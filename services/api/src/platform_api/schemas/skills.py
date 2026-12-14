"""Request and response models for /skills (docs/12-api.md#registry)."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from platform_core.definitions.common import Slug


class SkillCreate(BaseModel):
    name: Slug
    description: Annotated[str, Field(max_length=500)] = ""
    body: str = ""
    """Starts draft version 1 when not empty."""


class SkillOut(BaseModel):
    name: str
    description: str
    owner: str
    created_at: datetime
    latest_version: int | None
    draft_version: int | None
    versions: list[int]


class SkillVersionOut(BaseModel):
    skill: str
    version: int
    status: Literal["draft", "published"]
    body: str
    sha256: str
    note: str | None
    created_by: str
    created_at: datetime
    published_at: datetime | None
    used_by: list[str]
    """`agent@version` handles (`agent@draft` for drafts)."""


class DraftSave(BaseModel):
    body: Annotated[str, Field(min_length=1)]
    note: str | None = None


class SkillPublish(BaseModel):
    note: str | None = None


class DiffLineOut(BaseModel):
    kind: Literal["same", "added", "removed", "hunk"]
    text: str


class SkillDiffOut(BaseModel):
    from_version: int
    to_version: int
    lines: list[DiffLineOut]
