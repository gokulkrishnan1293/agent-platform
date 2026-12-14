"""The `data` shapes of run events whose kind fixes them (run-event.schema.json#/$defs)."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common import Contract, Id, OpenContract, Semver, Sha256, SkillRef

NonNegative = Annotated[int, Field(ge=0)]


class ContextBreakdown(Contract):
    """Estimated tokens per context section."""

    preamble: int | None = None
    skill: int | None = None
    memory: int | None = None
    inputs: int | None = None
    tool_results: int | None = None
    history: int | None = None


class ModelCallData(OpenContract):
    nullable = frozenset({"cost_usd"})

    model: str
    turn: Annotated[int, Field(ge=1)] | None = None
    tokens_in: NonNegative
    tokens_out: NonNegative
    skill: SkillRef | None = None
    skill_sha256: Sha256 | None = None
    context: ContextBreakdown | None = None
    tool_calls_requested: list[str] | None = None
    decision_summary: Annotated[str, Field(max_length=2000)] | None = None
    """Visible text the model returned with this call, truncated. Not hidden reasoning."""
    cost_usd: Annotated[float, Field(ge=0)] | None = None


class ToolCallData(OpenContract):
    tool: str
    version: Semver
    called_by: Literal["step", "model"]
    args: dict[str, object] | None = None
    result_summary: str | None = None
    status: Literal["ok", "error"]
    error: str | None = None
    duration_ms: NonNegative | None = None


class MemoryReadItem(OpenContract):
    memory_id: Id
    kind: str | None = None
    rank: Annotated[int, Field(ge=1)]
    score: float | None = None


class MemoryReadData(OpenContract):
    scope: str
    source: Literal["load_memory", "recall_memory"] | None = None
    items: list[MemoryReadItem]
