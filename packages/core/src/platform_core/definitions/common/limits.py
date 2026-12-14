"""Limits on one agent step's loop."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.common.base import Contract


class StepLimits(Contract):
    max_turns: Annotated[int, Field(ge=1)] = 10
    max_tool_calls: Annotated[int, Field(ge=0)] = 30
    max_tokens: Annotated[int, Field(ge=1)] | None = None
    max_invalid_outputs: Annotated[int, Field(ge=0)] = 2
    timeout_s: Annotated[float, Field(ge=1)] | None = None
