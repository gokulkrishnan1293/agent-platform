"""Model choice and sampling settings for an agent or an agent step."""

from typing import Annotated, Any

from pydantic import Field

from platform_core.definitions.common.base import Contract


class ModelSettings(Contract):
    name: str | None = None
    """Model id exactly as the LiteLLM proxy lists it; opaque to the platform."""
    temperature: Annotated[float, Field(ge=0, le=2)] | None = None
    max_tokens: Annotated[int, Field(ge=1)] | None = None
    params: dict[str, Any] | None = None
    """Extra provider params passed through LiteLLM."""
