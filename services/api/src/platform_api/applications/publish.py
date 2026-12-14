"""Previewing and publishing an application draft; publishing ungated, and making a version live."""

from dataclasses import asdict
from typing import Any

from sqlalchemy.orm import Session

from platform_api.applications.drafts import app_catalog, validate_app
from platform_core.authoring.applications import (
    ApplicationPublishPlan,
    prepare_application_publish,
    summarize_application_changes,
)
from platform_core.authoring.publishing import PublishRefused
from platform_core.authoring.validation import error
from platform_core.models import ModelCatalog
from platform_db.models import Application, ApplicationDraft, ApplicationVersion
from platform_db.repositories.applications import (
    application_versions,
    live_version,
    make_live,
    publish_application_version,
)

UNGATED = "Applications have no eval gate yet; confirm publishing ungated"


def app_changes(
    db: Session, models: ModelCatalog, application: Application, draft: ApplicationDraft
) -> dict[str, Any]:
    """The changes against the live version, the proposed version, and what would block publishing it."""
    live, latest = live_version(db, application), _latest(db, application)
    base = (live.definition, live.version) if live else (None, None)
    summary = summarize_application_changes(*base, latest, draft.definition)
    try:
        _plan(db, models, draft, summary.proposed_version, latest)
        blocking: list[dict[str, Any]] = []
    except PublishRefused as refused:
        blocking = [asdict(p) for p in refused.problems]
    return asdict(summary) | {"blocking": blocking}


def publish_app(
    db: Session,
    models: ModelCatalog,
    application: Application,
    draft: ApplicationDraft,
    version: str,
    note: str | None,
    user: str,
    ungated: bool,
    live_now: bool,
) -> ApplicationVersion:
    """Raises PublishRefused with every reason; with `live_now`, runs use the new version at once."""
    problems = [] if ungated else [error("ungated", UNGATED)]
    try:
        plan = _plan(db, models, draft, version, _latest(db, application))
    except PublishRefused as refused:
        raise PublishRefused(problems + refused.problems) from None
    if problems:
        raise PublishRefused(problems)
    stored = publish_application_version(db, application, plan, note, user)
    if live_now:
        make_live(db, application, stored)
    return stored


def _latest(db: Session, application: Application) -> str | None:
    versions = application_versions(db, application)
    return versions[0].version if versions else None


def _plan(
    db: Session, models: ModelCatalog, draft: ApplicationDraft, version: str, latest: str | None
) -> ApplicationPublishPlan:
    report = validate_app(db, models, draft.definition)
    return prepare_application_publish(draft.definition, report, app_catalog(db, models), version, latest)
