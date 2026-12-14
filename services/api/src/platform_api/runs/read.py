from fastapi.encoders import jsonable_encoder
from sqlalchemy import select

from platform_api.errors import ApiError
from platform_db.models import Agent, AgentVersion, ApplicationVersion, Run, RunItem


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
        "parent_run_id",
        "parent_step_id",
        "item_index",
    ]
    data = {key: getattr(run, key) for key in fields}
    if summary and run.agent_id:
        data.update(agent=summary[0], agent_version=summary[1] or "draft")
    elif run.agent_id:
        agent = db.get(Agent, run.agent_id)
        version = db.get(AgentVersion, run.agent_version_id) if run.agent_version_id else None
        data.update(agent=agent.name, agent_version=version.version if version else "draft")
    elif run.tool_name:
        data["tool"] = {"name": run.tool_name, "version": run.tool_version}
    if run.application_version_id:
        data["application_version"] = db.get(ApplicationVersion, run.application_version_id).version
    if run.application_version_id and not run.agent_id and summary is None:
        data["children"] = children(db, run)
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


def children(db, run) -> list[dict]:
    """A workflow run's child runs, in the order they started."""
    query = (
        select(Run.id, Run.parent_step_id, Run.item_index, Run.status, Agent.name)
        .join(Agent, Agent.id == Run.agent_id)
        .where(Run.parent_run_id == run.id)
        .order_by(Run.queued_at, Run.parent_step_id, Run.item_index)
    )
    return [
        dict(step_id=step, item_index=index, run_id=run_id, agent=agent, status=status)
        for run_id, step, index, status, agent in db.execute(query)
    ]
