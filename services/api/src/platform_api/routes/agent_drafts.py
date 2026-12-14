"""/agents/{name}/draft: read, save (validates), replace from a version, preview and publish."""

from fastapi import APIRouter

from platform_api.authoring import (
    changes,
    find_agent,
    find_agent_version,
    find_draft,
    publish,
    report_json,
    save,
    validate,
)
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.schemas.agent_drafts import ChangesOut, DraftIn, DraftOut, FromVersionIn, PublishIn
from platform_api.schemas.agents import AgentVersionOut
from platform_core.authoring.publishing import PublishRefused
from platform_db.models import AgentDraft

router = APIRouter(prefix="/agents/{name}/draft", tags=["agents"])


def _out(draft: AgentDraft, name: str, validation: dict[str, object]) -> DraftOut:
    fields = {"definition", "definition_hash", "updated_by", "updated_at"}
    return DraftOut.model_validate(
        {f: getattr(draft, f) for f in fields} | {"agent": name, "validation": validation}
    )


@router.get("", response_model=DraftOut)
def read_draft(name: str, db: Db, models: Models) -> DraftOut:
    """Validated again on read, so problems reflect the registry as it is now."""
    draft = find_draft(db, find_agent(db, name))
    return _out(draft, name, report_json(validate(db, models, draft.definition)))


@router.put("", response_model=DraftOut)
def save_draft(name: str, body: DraftIn, db: Db, models: Models, user: User) -> DraftOut:
    draft, report = save(db, models, find_agent(db, name), body.definition, user)
    db.commit()
    return _out(draft, name, report_json(report))


@router.post("/from-version", response_model=DraftOut)
def draft_from_version(name: str, body: FromVersionIn, db: Db, models: Models, user: User) -> DraftOut:
    agent = find_agent(db, name)
    version = find_agent_version(db, agent, body.version)
    draft, report = save(db, models, agent, version.definition, user)
    db.commit()
    return _out(draft, name, report_json(report))


@router.get("/changes", response_model=ChangesOut)
def read_changes(name: str, db: Db, models: Models) -> ChangesOut:
    agent = find_agent(db, name)
    return ChangesOut.model_validate(changes(db, models, agent, find_draft(db, agent)))


@router.post("/publish", response_model=AgentVersionOut, status_code=201)
def publish_draft(name: str, body: PublishIn, db: Db, models: Models, user: User) -> AgentVersionOut:
    agent = find_agent(db, name)
    try:
        version = publish(
            db, models, agent, find_draft(db, agent), body.version, body.note, user, body.ungated
        )
    except PublishRefused as refused:
        details = [p.__dict__ for p in refused.problems]
        raise ApiError(
            409, "publish_refused", f"can't publish {name}@{body.version}: {refused}", details
        ) from refused
    db.commit()
    return AgentVersionOut.model_validate(version, from_attributes=True)
