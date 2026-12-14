"""Finding an application, a linked agent and the run feedback belongs to, with 404s in the API's shape."""

from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_db.models import Application, ApplicationVersion, Run
from platform_db.repositories.applications import (
    Link,
    application_version,
    feedback_target,
    get_application,
    get_link,
)


def find_application(db: Session, name: str) -> Application:
    application = get_application(db, name)
    if application is None:
        raise ApiError(404, "application_not_found", f"no application named {name}")
    return application


def find_application_version(db: Session, application: Application, version: str) -> ApplicationVersion:
    found = application_version(db, application, version)
    if found is None:
        message = f"application {application.name} has no version {version}"
        raise ApiError(404, "application_version_not_found", message)
    return found


def find_link(db: Session, application: Application, agent: str) -> Link:
    link = get_link(db, application.id, agent)
    if link is None:
        raise ApiError(404, "agent_not_linked", f"agent {agent} is not linked to {application.name}")
    return link


def find_target(db: Session, link: Link, case_key: str, run_id: str | None) -> Run:
    run = feedback_target(db, link.row.application_id, link.agent.id, case_key, run_id)
    if run is None:
        named = f"run {run_id}" if run_id else "a succeeded run"
        raise ApiError(404, "run_not_found", f"no {named} of {link.agent.name} for case {case_key}")
    return run
