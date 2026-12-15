"""Model choice and sampling settings for an agent or an agent step."""

from typing import Annotated, Any, Literal

from pydantic import Field, model_validator

from platform_core.definitions.common.base import Contract


class Reasoning(Contract):
    """Ask the model to reason before it answers (docs/03-agents.md#reasoning)."""

    effort: Literal["low", "medium", "high"] | None = None
    budget_tokens: Annotated[int, Field(ge=1024)] | None = None
    """Wins over effort. Must be less than max_tokens when both are set (checked on save)."""

    @model_validator(mode="after")
    def _not_empty(self) -> "Reasoning":
        if self.effort is None and self.budget_tokens is None:
            raise ValueError("reasoning needs effort or budget_tokens")
        return self


class ModelSettings(Contract):
    nullable = frozenset({"reasoning"})

    name: str | None = None
    """Model id exactly as the LiteLLM proxy lists it; opaque to the platform."""
    temperature: Annotated[float, Field(ge=0, le=2)] | None = None
    max_tokens: Annotated[int, Field(ge=1)] | None = None
    reasoning: Reasoning | None = None
    """None when unset or, set to null on a step, to turn off the agent's reasoning."""
    params: dict[str, Any] | None = None
    """Extra provider params passed through LiteLLM. Not reasoning_effort or thinking: use reasoning."""


def effective_model(base: ModelSettings | None, own: ModelSettings | None) -> ModelSettings:
    """A step's settings over the agent's: fields the step sets win, params merge key by key.

    A step's `reasoning` replaces the agent's as a whole, and an explicit null turns it off.
    """
    base, own = base or ModelSettings(), own or ModelSettings()
    params = {**(base.params or {}), **(own.params or {})}
    merged = base.to_json() | own.to_json() | ({"params": params} if params else {})
    return ModelSettings.model_validate(merged)
