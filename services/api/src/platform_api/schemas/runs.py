from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Slug, VersionOrDraft
from platform_core.definitions.runs import MemoryMode


class SessionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    agent: Slug


class RunRequest(SessionRequest):
    version: VersionOrDraft = "draft"
    input: dict[str, Any]
    mode: Literal["playground"] = "playground"
    session_id: str | None = None
    memory_mode: MemoryMode = "on"
    case_key: str | None = Field(None, min_length=1, max_length=200)
    """Default: a hash of the input."""
