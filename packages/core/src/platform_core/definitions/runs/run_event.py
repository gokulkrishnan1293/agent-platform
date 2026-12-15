"""One event in a run's trace (run-event.schema.json)."""

from typing import Annotated, Any, Literal

from pydantic import Field, model_validator

from platform_core.definitions.common import BlobRef, Contract, Id, Timestamp
from platform_core.definitions.runs.event_data import (
    MemoryReadData,
    MemoryWriteData,
    ModelCallData,
    ToolCallData,
)

EventKind = Literal[
    "run_started",
    "run_finished",
    "step_started",
    "step_finished",
    "model_call",
    "tool_call",
    "memory_read",
    "memory_write",
    "validation",
    "log",
    "error",
]

TYPED_DATA: dict[str, type[Contract]] = {
    "model_call": ModelCallData,
    "tool_call": ToolCallData,
    "memory_read": MemoryReadData,
    "memory_write": MemoryWriteData,
}
"""Kinds whose `data` has a fixed shape; other kinds carry free-form data."""


class RunEvent(Contract):
    nullable = frozenset({"item_index"})

    id: Id
    run_id: Id
    seq: Annotated[int, Field(ge=1)]
    parent_id: Id | None = None
    step_id: str | None = None
    item_index: int | None = None
    kind: EventKind
    ts: Timestamp
    duration_ms: Annotated[int, Field(ge=0)] | None = None
    blob: BlobRef | None = None
    data: dict[str, Any]

    @model_validator(mode="after")
    def _check_data(self) -> "RunEvent":
        self.typed_data()
        return self

    def typed_data(self) -> Contract | dict[str, Any]:
        """`data` parsed into its kind's model, or the plain dict for free-form kinds."""
        model = TYPED_DATA.get(self.kind)
        return model.model_validate(self.data) if model else self.data
