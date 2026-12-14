"""Queue a workflow run of an application's live version, with every agent step's pin snapshotted."""

from jsonschema import Draft202012Validator
from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_api.runs import snapshot
from platform_core.authoring.publishing import definition_hash
from platform_core.ids import IdPrefix, new_id
from platform_db.models import Application, ApplicationVersion, Job, Run


def children(db: Session, models, live: ApplicationVersion) -> dict[str, dict]:
    """Per agent step: the agent, its pinned version, the definition's hash and the skills' bodies."""
    specs = {}
    for step in live.definition["steps"]:
        if step["type"] != "agent":
            continue
        pin = step["agent"]
        agent, version_id, definition, skills = snapshot(db, models, pin["name"], pin["version"])
        specs[step["id"]] = dict(
            agent_id=agent.id,
            agent_version_id=version_id,
            definition_hash=definition_hash(definition.to_json()),
            skills=skills,
        )
    return specs


def start_workflow(
    db: Session, models, user: str, application: Application, live: ApplicationVersion, body
) -> Run:
    error = next(Draft202012Validator(live.definition["input_schema"]).iter_errors(body.input), None)
    if error:
        raise ApiError(422, "invalid_input", f"{error.json_path}: {error.message}")
    run = Run(
        id=new_id(IdPrefix.RUN),
        mode="application",
        application_id=application.id,
        application_version_id=live.id,
        definition_hash=definition_hash(live.definition),
        case_key=body.case_key,
        memory_mode="on",
        input=body.input,
        created_by=user,
        status="queued",
    )
    db.add(run)
    db.flush()
    payload = dict(run_id=run.id, children=children(db, models, live))
    db.add(Job(id=new_id(IdPrefix.JOB), kind="run", payload=payload))
    return run
