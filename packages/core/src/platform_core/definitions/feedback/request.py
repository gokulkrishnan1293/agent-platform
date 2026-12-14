"""A consuming system's final answer for a case (POST /applications/{app}/feedback)."""

from typing import Annotated, Any

from pydantic import Field

from platform_core.definitions.common import Contract, Id, Slug


class FeedbackRequest(Contract):
    agent: Slug
    case_key: Annotated[str, Field(max_length=200)]
    run_id: Id | None = None
    """Default: the latest succeeded run for the case key."""
    revision: Annotated[int, Field(ge=1)]
    final_answer: dict[str, Any]
    """In the application's format (mapped by the policy's mapper) or in the agent's output contract."""
    partial: bool | None = None
    """Overrides the policy for this request."""
    source: str | None = None
