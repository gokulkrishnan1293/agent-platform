"""/applications/{name}/versions: list, read one, and make one live (which is also how to roll back)."""

from fastapi import APIRouter

from platform_api.applications import find_application, find_application_version, version_summary
from platform_api.deps import Db
from platform_api.errors import ApiError
from platform_api.schemas.application_drafts import ApplicationVersionOut, ApplicationVersionSummary
from platform_db.repositories.applications import application_versions, make_live

router = APIRouter(prefix="/applications/{name}/versions", tags=["applications"])


@router.get("", response_model=list[ApplicationVersionSummary])
def browse(name: str, db: Db) -> list[ApplicationVersionSummary]:
    """Newest first, the live one marked."""
    application = find_application(db, name)
    return [
        ApplicationVersionSummary.model_validate(version_summary(v, application.live_version_id))
        for v in application_versions(db, application)
    ]


@router.get("/{version}", response_model=ApplicationVersionOut)
def read(name: str, version: str, db: Db) -> ApplicationVersionOut:
    application = find_application(db, name)
    found = find_application_version(db, application, version)
    data = version_summary(found, application.live_version_id) | {"definition": found.definition}
    return ApplicationVersionOut.model_validate(data)


@router.post("/{version}/make-live", response_model=ApplicationVersionOut)
def make_version_live(name: str, version: str, db: Db) -> ApplicationVersionOut:
    application = find_application(db, name)
    found = find_application_version(db, application, version)
    if found.status != "published":
        raise ApiError(409, "version_deprecated", f"{name}@{version} is deprecated")
    try:
        make_live(db, application, found)
    except LookupError as gone:
        raise ApiError(409, "agent_version_missing", str(gone)) from gone
    db.commit()
    data = version_summary(found, application.live_version_id) | {"definition": found.definition}
    return ApplicationVersionOut.model_validate(data)
