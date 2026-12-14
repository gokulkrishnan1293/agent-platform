"""Validating and saving application drafts (docs/09-applications.md#versions-drafts-and-publishing)."""

from typing import Any

from sqlalchemy.orm import Session

from platform_api.authoring import report_json
from platform_api.authoring.drafts import EMPTY_OBJECT, listed_models
from platform_api.errors import ApiError
from platform_api.schemas.application_drafts import ApplicationDraftOut
from platform_core.authoring.applications import validate_application
from platform_core.authoring.publishing import definition_hash
from platform_core.authoring.validation import DraftReport
from platform_core.models import ModelCatalog
from platform_db.models import Application, ApplicationDraft
from platform_db.repositories.applications import (
    DbApplicationCatalog,
    get_application_draft,
    save_application_draft,
)


def empty_application(name: str, description: str | None) -> dict[str, Any]:
    """A new application's draft, like a new agent's: open contracts and no steps yet."""
    described = {"description": description} if description else {}
    contracts = {"input_schema": EMPTY_OBJECT, "output_schema": EMPTY_OBJECT}
    return {"name": name, "version": "draft", **described, **contracts, "steps": []}


def app_catalog(db: Session, models: ModelCatalog) -> DbApplicationCatalog:
    return DbApplicationCatalog(db, listed_models(models))


def validate_app(db: Session, models: ModelCatalog, definition: dict[str, Any]) -> DraftReport:
    return validate_application(definition, app_catalog(db, models))


def save_app(
    db: Session, models: ModelCatalog, application: Application, definition: dict[str, Any], user: str
) -> tuple[ApplicationDraft, DraftReport]:
    """Store the draft whatever its problems; name and `version: draft` always come from the application."""
    definition = definition | {"name": application.name, "version": "draft"}
    report = validate_app(db, models, definition)
    hashed = definition_hash(definition)
    return save_application_draft(db, application, definition, hashed, report_json(report), user), report


def find_app_draft(db: Session, application: Application) -> ApplicationDraft:
    draft = get_application_draft(db, application)
    if draft is None:
        raise ApiError(404, "draft_not_found", f"application {application.name} has no draft")
    return draft


def draft_out(draft: ApplicationDraft, name: str, report: DraftReport) -> ApplicationDraftOut:
    fields = ("definition", "definition_hash", "updated_by", "updated_at")
    data = {f: getattr(draft, f) for f in fields} | {"application": name, "validation": report_json(report)}
    return ApplicationDraftOut.model_validate(data)
