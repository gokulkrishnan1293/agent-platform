"""Applications, their linked agents and their feedback as the API returns them."""

from typing import Any

from fastapi.encoders import jsonable_encoder

from platform_db.models import Application, Feedback
from platform_db.repositories.applications import Link


def link_view(link: Link, to_review: int = 0) -> dict[str, Any]:
    return dict(
        agent=link.agent.name,
        pinned_version=link.version.version,
        version_status=link.version.status,
        memory_mode=link.row.memory_mode,
        feedback_policy=link.row.feedback_policy,
        linked_at=link.row.linked_at,
        updated_at=link.row.updated_at,
        to_review=to_review,
    )


def application_view(application: Application, agents: list[dict[str, Any]]) -> dict[str, Any]:
    fields = ("id", "name", "description", "status", "created_at")
    return jsonable_encoder({k: getattr(application, k) for k in fields} | {"agents": agents})


def feedback_row(feedback: Feedback, agent: str, counts: dict[str, int]) -> dict[str, Any]:
    fields = ("id", "run_id", "case_key", "revision", "status", "source", "received_at", "processed_at")
    data = {k: getattr(feedback, k) for k in fields} | {"agent": agent, "outcomes": counts}
    return jsonable_encoder(data | ({"error": feedback.error} if feedback.error else {}))
