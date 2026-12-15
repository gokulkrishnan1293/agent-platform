"""Structured bodies for memory kinds whose shape is fixed (memory-item.schema.json#/$defs)."""

from typing import Annotated, Any, Literal

from pydantic import Field

from platform_core.definitions.common import Id, OpenContract, Timestamp, Usage


class EpisodeStep(OpenContract):
    step_id: str | None = None
    tool_calls: dict[str, int] | None = None
    turns: int | None = None


class EpisodeFetch(OpenContract):
    ref: str | None = None
    label: str | None = None
    cited: bool | None = None


class EpisodeRetry(OpenContract):
    step_id: str | None = None
    changed_result: bool | None = None


class EpisodeBody(OpenContract):
    run_id: Id | None = None
    steps: list[EpisodeStep] | None = None
    fetched: list[EpisodeFetch] | None = None
    retries: list[EpisodeRetry] | None = None
    validation_passed: bool | None = None
    usage: Usage | None = None
    review_status: Literal["awaiting_feedback", "reviewed", "unreviewed"] | None = None
    review_due_at: Timestamp | None = None
    outcome_counts: dict[str, int] | None = None


class CorrectionBody(OpenContract):
    nullable = frozenset({"agent_value", "final_value"})

    collection: str
    outcome: Literal["corrected", "extra", "missed"]
    item_id: Id | None = None
    agent_value: dict[str, Any] | None = None
    final_value: dict[str, Any] | None = None
    changed_fields: list[str] | None = None
    producer_step: str | None = None


class ProposedText(OpenContract):
    text: Annotated[str, Field(max_length=300)]
    run_id: Id


class LessonBody(OpenContract):
    """Lessons and facts; set for items the agent wrote with `remember`."""

    producer_step: str | None = None
    proposed_texts: Annotated[list[ProposedText], Field(max_length=5)] | None = None
    """Other wordings from runs that supported it, newest first, for a reviewer to adopt."""
