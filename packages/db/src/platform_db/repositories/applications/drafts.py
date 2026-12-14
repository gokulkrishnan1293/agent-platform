"""An application's one editable draft (docs/09-applications.md#versions-drafts-and-publishing)."""

from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from platform_db.models import Application, ApplicationDraft


def get_application_draft(db: Session, application: Application) -> ApplicationDraft | None:
    return db.get(ApplicationDraft, application.id)


def save_application_draft(
    db: Session,
    application: Application,
    definition: dict[str, Any],
    definition_hash: str,
    validation: dict[str, Any],
    user: str,
) -> ApplicationDraft:
    """Store the draft as given, with its validation result, whether or not it has problems."""
    draft = get_application_draft(db, application)
    if draft is None:
        draft = ApplicationDraft(application_id=application.id)
        db.add(draft)
    draft.definition, draft.definition_hash, draft.validation = definition, definition_hash, validation
    draft.updated_by, draft.updated_at = user, func.now()  # type: ignore[assignment]
    db.flush()
    db.refresh(draft)
    return draft
