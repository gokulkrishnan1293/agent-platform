"""/applications/{name}/draft: read, save (validates), replace from a version, preview and publish."""

from fastapi import APIRouter

from platform_api.applications import (
    app_changes,
    draft_out,
    find_app_draft,
    find_application,
    find_application_version,
    publish_app,
    save_app,
    validate_app,
    version_summary,
)
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.agent_drafts import DraftIn, FromVersionIn
from platform_api.schemas.application_drafts import (
    ApplicationChangesOut,
    ApplicationDraftOut,
    ApplicationPublishIn,
    ApplicationVersionOut,
)
from platform_core.authoring.publishing import PublishRefused

router = APIRouter(prefix="/applications/{name}/draft", tags=["applications"])


@router.get("", response_model=ApplicationDraftOut)
def read_draft(name: str, db: Db, models: Models) -> ApplicationDraftOut:
    """Validated again on read, so problems reflect the registry as it is now."""
    draft = find_app_draft(db, find_application(db, name))
    return draft_out(draft, name, validate_app(db, models, draft.definition))


@router.put("", response_model=ApplicationDraftOut)
def save_draft(name: str, body: DraftIn, db: Db, models: Models, user: User) -> ApplicationDraftOut:
    draft, report = save_app(db, models, find_application(db, name), body.definition, user)
    db.commit()
    return draft_out(draft, name, report)


@router.post("/from-version", response_model=ApplicationDraftOut)
def draft_from_version(
    name: str, body: FromVersionIn, db: Db, models: Models, user: User
) -> ApplicationDraftOut:
    application = find_application(db, name)
    version = find_application_version(db, application, body.version)
    draft, report = save_app(db, models, application, version.definition, user)
    db.commit()
    return draft_out(draft, name, report)


@router.get("/changes", response_model=ApplicationChangesOut)
def read_changes(name: str, db: Db, models: Models) -> ApplicationChangesOut:
    application = find_application(db, name)
    return ApplicationChangesOut.model_validate(
        app_changes(db, models, application, find_app_draft(db, application))
    )


@router.post("/publish", response_model=ApplicationVersionOut, status_code=201)
def publish_draft(
    name: str, body: ApplicationPublishIn, db: Db, models: Models, user: User
) -> ApplicationVersionOut:
    application = find_application(db, name)
    draft = find_app_draft(db, application)
    try:
        version = publish_app(
            db, models, application, draft, body.version, body.note, user, body.ungated, body.make_live
        )
    except PublishRefused as refused:
        details = [p.__dict__ for p in refused.problems]
        raise ApiError(
            409, "publish_refused", f"can't publish {name}@{body.version}: {refused}", details
        ) from None
    db.commit()
    data = version_summary(version, application.live_version_id) | {"definition": version.definition}
    return ApplicationVersionOut.model_validate(data)
