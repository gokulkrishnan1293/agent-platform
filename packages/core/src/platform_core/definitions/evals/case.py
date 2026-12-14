"""One eval case: an input and the output expected for it."""

from typing import Annotated, Any, Literal

from pydantic import Field

from platform_core.definitions.common import Contract, Id


class EvalCase(Contract):
    id: Id | None = None
    eval_set: str
    revision: Annotated[int, Field(ge=1)] | None = None
    input: dict[str, Any]
    """Valid against the agent's input_schema."""
    expected: dict[str, Any]
    """Valid against the agent's output_schema, or a partial of it."""
    tags: list[str] | None = None
    source: Literal["manual", "upload", "playground", "feedback"]
    source_ref: str | None = None
    """Run id or feedback id the case came from."""
