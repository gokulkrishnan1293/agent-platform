import itertools

from fastapi import APIRouter, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import defer

from platform_api.deps import Db, Models, User
from platform_api.runs import enqueue, find_run, serialize, snapshot
from platform_api.schemas.runs import RunRequest
from platform_db.models import Agent, AgentVersion, Job, Run

router = APIRouter(tags=["runs"])


@router.post("/runs", status_code=202)
def start(body: RunRequest, db: Db, models: Models, user: User):
    return enqueue(body, db, models, user)


@router.get("/runs")
def recent(
    db: Db,
    agent: str | None = None,
    version: str | None = None,
    status: str | None = None,
    mode: str | None = None,
    application_id: str | None = None,
    session_id: str | None = None,
    parent_run_id: str | None = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    query = (
        select(Run, Agent.name, AgentVersion.version)
        .options(defer(Run.input), defer(Run.output), defer(Run.definition_snapshot))
        .outerjoin(Agent, Run.agent_id == Agent.id)
        .outerjoin(AgentVersion, Run.agent_version_id == AgentVersion.id)
    )
    if version == "draft":
        query = query.where(Run.agent_id.is_not(None), Run.agent_version_id.is_(None))
    elif version:
        query = query.where(AgentVersion.version == version)
    for field, value in [
        (Agent.name, agent),
        (Run.mode, mode),
        (Run.status, status),
        (Run.application_id, application_id),
        (Run.session_id, session_id),
    ]:
        if value:
            query = query.where(field == value)
    query = query.where(Run.parent_run_id == parent_run_id if parent_run_id else Run.parent_run_id.is_(None))
    rows = db.execute(query.order_by(Run.queued_at.desc(), Run.id).offset(offset).limit(limit))
    return [serialize(db, row, summary=(name, version_id)) for row, name, version_id in rows]


@router.get("/runs/{run_id}")
def read(run_id: str, db: Db):
    return serialize(db, find_run(db, run_id))


@router.post("/runs/{run_id}/cancel", status_code=202)
def cancel(run_id: str, db: Db):
    find_run(db, run_id)
    child_ids = select(Run.id).where(Run.parent_run_id == run_id)
    jobs = db.scalars(
        select(Job)
        .where(
            Job.kind == "run",
            or_(Job.payload["run_id"].astext == run_id, Job.payload["run_id"].astext.in_(child_ids)),
            Job.status.in_(["queued", "running"]),
        )
        .with_for_update()
    ).all()
    for job in jobs:
        job.payload = job.payload | {"cancel": True}
    db.commit()
    own = any(job.payload["run_id"] == run_id for job in jobs)
    return {"run_id": run_id, "requested": own}


@router.get("/agents/{name}/graph")
def graph(name: str, db: Db, models: Models, version: str = "draft"):
    _, _, agent, _ = snapshot(db, models, name, version)
    nodes = [{"id": "load_memory", "locked": True}]
    nodes.extend(dict(id=s.id, type=s.type, locked=False, for_each=s.for_each) for s in agent.steps)
    nodes.extend(dict(id=key, locked=True) for key in ("validate_output", "write_episode"))
    edges = [{"source": a["id"], "target": b["id"]} for a, b in itertools.pairwise(nodes)]
    return dict(nodes=nodes, edges=edges)
