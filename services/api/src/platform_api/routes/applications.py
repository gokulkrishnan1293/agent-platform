"""/applications: create (with an empty draft), copy, list, read, update (docs/09-applications.md)."""

from fastapi import APIRouter
from sqlalchemy.exc import IntegrityError

from platform_api.applications import application_detail, empty_application, find_application, save_app
from platform_api.applications.copy import app_copy_source
from platform_api.authoring.copy import copied_definition
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.applications import ApplicationIn, ApplicationUpdate
from platform_api.schemas.copies import CopyIn
from platform_db.repositories.applications import create_application, list_applications

router = APIRouter(tags=["applications"])


@router.get("/applications")
def browse(db: Db):
    return [application_detail(db, application) for application in list_applications(db)]


@router.post("/applications", status_code=201)
def create(body: ApplicationIn, db: Db, models: Models, user: User):
    """Creates the application with an empty draft; nothing runs until a version is published."""
    try:
        application = create_application(db, body.name, body.description)
        save_app(db, models, application, empty_application(body.name, body.description), user)
        db.commit()
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an application named {body.name} exists") from taken
    return application_detail(db, application)


@router.post("/applications/{name}/copy", status_code=201)
def copy(name: str, body: CopyIn, db: Db, models: Models, user: User):
    """A new application drafted from this one's live version; memory, runs and feedback stay behind."""
    source = find_application(db, name)
    description = source.description if body.description is None else body.description
    definition = copied_definition(app_copy_source(db, source), description)
    try:
        application = create_application(db, body.name, description)
        save_app(db, models, application, definition, user)
        db.commit()
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an application named {body.name} exists") from taken
    return application_detail(db, application)


@router.get("/applications/{name}")
def read(name: str, db: Db):
    return application_detail(db, find_application(db, name))


@router.put("/applications/{name}")
def update(name: str, body: ApplicationUpdate, db: Db):
    application = find_application(db, name)
    for field in body.model_fields_set:
        setattr(application, field, getattr(body, field))
    db.commit()
    return application_detail(db, application)
