from dataclasses import asdict

from jsonschema import Draft202012Validator

from platform_api.authoring import (
    find_agent,
    find_agent_version,
    find_draft,
    find_skill,
    find_version,
    validate,
)
from platform_api.deps import Db, Models
from platform_api.errors import ApiError
from platform_api.schemas.runs import RunRequest
from platform_core.authoring.publishing import definition_hash
from platform_core.definitions.agents import AgentDefinition, AgentStep
from platform_core.ids import IdPrefix, new_id
from platform_core.memory import input_case_key
from platform_db.models import Job, PlaygroundSession, Run
from platform_db.repositories.agents import DbDraftCatalog


def snapshot(db: Db, models: Models, name: str, version: str):
    agent = find_agent(db, name)
    draft = version == "draft"
    source = find_draft(db, agent) if draft else find_agent_version(db, agent, version)
    report = validate(db, models, source.definition)
    if report.has_errors:
        errors = [asdict(p) for p in report.problems if p.severity == "error"]
        raise ApiError(422, "invalid_definition", errors[0]["message"], errors)
    definition = AgentDefinition.model_validate(source.definition)
    skills = {}
    catalog = DbDraftCatalog(db, None)
    for step in definition.steps:
        if isinstance(step, AgentStep):
            skill = find_version(db, find_skill(db, step.skill.name), str(step.skill.version))
            skills[step.id] = {"body": skill.body, "sha256": skill.sha256}
            refs = step.tools or []
        else:
            refs = [step.tool]
        for ref in refs:
            tool = catalog.tool(ref.name, ref.version)
            if not tool or ref.name == "submit_output":
                raise ApiError(422, "invalid_tool", f"Unavailable tool {ref.name}")
            ref.version = tool.version
    return agent, None if draft else source.id, definition, skills


def create_run(db: Db, user: str, prepared, inputs: dict, **fields) -> Run:
    """Queues a run of a prepared snapshot (`snapshot`'s result) after checking its input."""
    agent, version, definition, skills = prepared
    error = next(Draft202012Validator(definition.input_schema).iter_errors(inputs), None)
    if error:
        raise ApiError(422, "invalid_input", f"{error.json_path}: {error.message}")
    frozen = definition.to_json()
    run = Run(
        id=new_id(IdPrefix.RUN),
        agent_id=agent.id,
        agent_version_id=version,
        definition_snapshot=None if version else frozen,
        definition_hash=definition_hash(frozen),
        input=inputs,
        created_by=user,
        status="queued",
        **fields,
    )
    db.add(run)
    db.flush()
    db.add(Job(id=new_id(IdPrefix.JOB), kind="run", payload={"run_id": run.id, "skills": skills}))
    return run


def enqueue(body: RunRequest, db: Db, models: Models, user: str):
    prepared = snapshot(db, models, body.agent, body.version)
    if body.session_id is not None:
        session = db.get(PlaygroundSession, body.session_id, with_for_update=True)
        owner = prepared[0].id
        if not session or session.ended_at or session.created_by != user or session.agent_id != owner:
            raise ApiError(409, "invalid_session", "Start a new session for this agent")
    if body.memory_mode == "frozen":
        raise ApiError(422, "invalid_memory_mode", "memory frozen is for eval runs; use on or off")
    run = create_run(
        db,
        user,
        prepared,
        body.input,
        mode=body.mode,
        memory_mode=body.memory_mode,
        case_key=body.case_key or input_case_key(body.input),
        session_id=body.session_id,
    )
    db.commit()
    return {"run_id": run.id}
