"""Applications, their linked agents and their feedback as the API returns them."""

from typing import Any

from fastapi.encoders import jsonable_encoder

from platform_db.models import Application, ApplicationDraft, ApplicationVersion, Feedback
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


def application_view(
    application: Application,
    agents: list[dict[str, Any]],
    live: ApplicationVersion | None,
    draft: ApplicationDraft | None,
) -> dict[str, Any]:
    """`agents` are the links, which follow the live version; `draft` says if there is more to publish."""
    fields = ("id", "name", "description", "status", "created_at")
    data = {k: getattr(application, k) for k in fields} | {"agents": agents}
    data["live_version"] = live.version if live else None
    data["draft"] = draft_summary(draft, live) if draft else None
    return jsonable_encoder(data)


def draft_summary(draft: ApplicationDraft, live: ApplicationVersion | None) -> dict[str, Any]:
    problems = (draft.validation or {}).get("problems") or []
    unpublished = live is None or _unversioned(draft.definition) != _unversioned(live.definition)
    errors = sum(1 for p in problems if p.get("severity") == "error")
    steps = len(draft.definition.get("steps") or [])
    return dict(updated_at=draft.updated_at, errors=errors, steps=steps, unpublished_changes=unpublished)


def version_summary(version: ApplicationVersion, live_id: str | None) -> dict[str, Any]:
    fields = ("version", "status", "note", "definition_hash", "published_by", "published_at")
    return {f: getattr(version, f) for f in fields} | {"live": version.id == live_id}


def _unversioned(definition: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in definition.items() if key != "version"}


def feedback_row(feedback: Feedback, agent: str, counts: dict[str, int]) -> dict[str, Any]:
    fields = ("id", "run_id", "case_key", "revision", "status", "source", "received_at", "processed_at")
    data = {k: getattr(feedback, k) for k in fields} | {"agent": agent, "outcomes": counts}
    return jsonable_encoder(data | ({"error": feedback.error} if feedback.error else {}))
