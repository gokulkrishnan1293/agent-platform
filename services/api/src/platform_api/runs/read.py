from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from platform_api.errors import ApiError
from platform_db.models import Agent, AgentVersion, Run, RunItem


def find_run(db, run_id):
    run = db.get(Run, run_id)
    if not run:
        raise ApiError(404, "not_found", "Run not found")
    return run


def serialize(db, run, summary=None):
    fields = [
        "id",
        "mode",
        "memory_mode",
        "session_id",
        "status",
        "usage",
        "error",
        "created_by",
        "queued_at",
        "started_at",
        "ended_at",
        "definition_hash",
        "application_id",
        "case_key",
    ]
    data = {key: getattr(run, key) for key in fields}
    if summary and run.agent_id:
        data.update(agent=summary[0], agent_version=summary[1] or "draft")
    elif run.agent_id:
        agent = db.get(Agent, run.agent_id)
        version = db.get(AgentVersion, run.agent_version_id) if run.agent_version_id else None
        data.update(agent=agent.name, agent_version=version.version if version else "draft")
    else:
        data["tool"] = {"name": run.tool_name, "version": run.tool_version}
    if summary is None:
        items = db.scalars(
            select(RunItem).where(RunItem.run_id == run.id).order_by(RunItem.collection, RunItem.index)
        )
        data.update(
            input=run.input,
            output=run.output,
            items=[jsonable_encoder(item, exclude={"run_id"}, exclude_none=True) for item in items],
        )
    return {k: v for k, v in data.items() if v is not None}
