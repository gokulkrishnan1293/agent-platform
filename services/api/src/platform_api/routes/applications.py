"""/applications: create, list, read, update, and link or re-pin agents (docs/09-applications.md)."""

from fastapi import APIRouter
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from platform_api.applications import application_view, check_policy, find_application, link_view
from platform_api.authoring import find_agent, find_agent_version
from platform_api.deps import Db, Registry
from platform_api.errors import ApiError
from platform_api.schemas.applications import ApplicationIn, ApplicationUpdate, LinkIn
from platform_core.definitions.agents import AgentDefinition
from platform_db.models import Application, Memory
from platform_db.repositories.applications import (
    create_application,
    get_link,
    link_agent,
    links_of,
    list_applications,
)

router = APIRouter(tags=["applications"])


def _view(db: Db, application: Application) -> dict:
    waiting = select(Memory.agent_id, func.count()).where(
        Memory.application_id == application.id, Memory.status == "candidate"
    )
    counts = dict(db.execute(waiting.group_by(Memory.agent_id)).all())
    links = links_of(db, application.id)
    return application_view(application, [link_view(k, counts.get(k.agent.id, 0)) for k in links])


@router.get("/applications")
def browse(db: Db):
    return [_view(db, application) for application in list_applications(db)]


@router.post("/applications", status_code=201)
def create(body: ApplicationIn, db: Db):
    try:
        application = create_application(db, body.name, body.description)
        db.commit()
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"an application named {body.name} exists") from taken
    return _view(db, application)


@router.get("/applications/{name}")
def read(name: str, db: Db):
    return _view(db, find_application(db, name))


@router.put("/applications/{name}")
def update(name: str, body: ApplicationUpdate, db: Db):
    application = find_application(db, name)
    for field in body.model_fields_set:
        setattr(application, field, getattr(body, field))
    db.commit()
    return _view(db, application)


@router.put("/applications/{name}/agents/{agent_name}")
def link(name: str, agent_name: str, body: LinkIn, db: Db, registry: Registry):
    """Links the agent (its memory scope starts empty) or re-pins it; memory is kept across versions."""
    application = find_application(db, name)
    agent = find_agent(db, agent_name)
    version = find_agent_version(db, agent, body.version)
    if version.status != "published":
        raise ApiError(409, "version_deprecated", f"{agent.name}@{version.version} is deprecated")
    policy = body.feedback_policy.to_json() if body.feedback_policy else None
    if policy is not None:
        check_policy(policy, AgentDefinition.model_validate(version.definition), registry)
    link_agent(db, application, agent, version, body.memory_mode, policy)
    db.commit()
    found = get_link(db, application.id, agent.name)
    assert found is not None
    return link_view(found)
