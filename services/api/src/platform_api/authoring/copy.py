"""What a copy starts from (docs/03-agents.md#versions-drafts-and-publishing)."""

from typing import Any

from sqlalchemy.orm import Session

from platform_api.authoring.agent_lookup import find_draft
from platform_db.models import Agent
from platform_db.repositories.agents import agent_versions


def copied_definition(
    definition: dict[str, Any], description: str | None, without: tuple[str, ...] = ()
) -> dict[str, Any]:
    """The source definition with the copy's description and without `without`; save sets name and version."""
    kept = {key: value for key, value in definition.items() if key not in {"description", *without}}
    return kept | ({"description": description} if description else {})


def agent_copy_source(db: Session, agent: Agent) -> dict[str, Any]:
    """The newest published (not deprecated) version, or the draft when there is none."""
    published = [v for v in agent_versions(db, agent) if v.status == "published"]
    return published[0].definition if published else find_draft(db, agent).definition
