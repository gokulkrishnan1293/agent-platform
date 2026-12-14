"""/applications/{name}: rename and delete (docs/09-applications.md#versions-drafts-and-publishing)."""

from fastapi import APIRouter, Response, status
from sqlalchemy.exc import IntegrityError

from platform_api.applications import application_detail, find_app_draft, find_application, save_app
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.applications import ApplicationRename
from platform_db.repositories.applications import archive_application, rename_application

router = APIRouter(tags=["applications"])


@router.patch("/applications/{name}")
def rename(name: str, body: ApplicationRename, db: Db, models: Models, user: User):
    """Never refused for use: nothing in the platform names an application; its callers must follow."""
    application = find_application(db, name)
    if body.name != name:
        try:
            rename_application(db, application, body.name)
        except IntegrityError as taken:
            raise ApiError(409, "name_taken", f"an application named {body.name} exists") from taken
        save_app(db, models, application, find_app_draft(db, application).definition, user)
        db.commit()
    return application_detail(db, application)


@router.delete("/applications/{name}", status_code=status.HTTP_204_NO_CONTENT)
def delete(name: str, db: Db) -> Response:
    """Runs and feedback calls for it get 404 from now on; its history and memory are kept."""
    archive_application(db, find_application(db, name))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
