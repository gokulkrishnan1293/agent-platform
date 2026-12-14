from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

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
    memory_mode: MemoryMode = "off"
