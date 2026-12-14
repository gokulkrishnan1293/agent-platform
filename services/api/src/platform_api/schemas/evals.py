"""Request bodies for eval sets, cases and eval runs (docs/12-api.md#evaluation)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from platform_core.definitions.common import Slug, VersionOrDraft


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvalSetIn(Body):
    name: Slug
    description: str | None = None
    scoring: dict[str, Any] = Field(default_factory=dict)


class EvalSetUpdate(Body):
    description: str | None = None
    scoring: dict[str, Any]


class CaseIn(Body):
    input: dict[str, Any]
    expected: dict[str, Any]
    tags: list[str] = Field(default_factory=list)


class RunToCase(Body):
    eval_set: str
    """Eval set id."""
    expected: dict[str, Any] | None = None
    """The corrected output; the run's own output when left out."""
    tags: list[str] = Field(default_factory=list)


class EvalRunIn(Body):
    eval_set: str
    """Eval set id."""
    version: VersionOrDraft = "draft"
    memory_mode: Literal["off", "frozen"] = "off"
    concurrency: int = Field(4, ge=1, le=32)
