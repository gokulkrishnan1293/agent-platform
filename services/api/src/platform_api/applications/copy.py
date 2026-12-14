"""What an application copy starts from (docs/09-applications.md#versions-drafts-and-publishing)."""

from typing import Any

from sqlalchemy.orm import Session

from platform_api.applications.drafts import find_app_draft
from platform_db.models import Application
from platform_db.repositories.applications import live_version


def app_copy_source(db: Session, application: Application) -> dict[str, Any]:
    """The live version, or the draft when nothing is live."""
    live = live_version(db, application)
    return live.definition if live else find_app_draft(db, application).definition
