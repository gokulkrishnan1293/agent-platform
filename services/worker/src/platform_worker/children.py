"""A workflow's agent steps as child runs: created once per (step, item), run in the workflow's worker."""

import asyncio

from jsonschema import Draft202012Validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_core.runtime import ChildFailed, StepFailure
from platform_db.models import AgentVersion, Job, Run
from platform_db.repositories.jobs import claim_job, owned

FINAL = ("succeeded", "failed", "cancelled")


def ensure_child(db: Session, work, step, args: dict, index: int | None) -> tuple[str, str]:
    """The child run's job and run ids; on resume, the ones made before."""
    parent = db.get_one(Run, work.run_id)
    found = db.scalar(
        select(Run).where(
            Run.parent_run_id == parent.id,
            Run.parent_step_id == step.id,
            Run.item_index.is_(None) if index is None else Run.item_index == index,
        )
    )
    if found:
        job = db.scalar(select(Job.id).where(Job.payload["run_id"].astext == found.id))
        return job or "", found.id
    spec = work.children[step.id]
    schema = db.get_one(AgentVersion, spec["agent_version_id"]).definition["input_schema"]
    error = next(Draft202012Validator(schema).iter_errors(args), None)
    if error:
        raise StepFailure("invalid_input", f"{error.json_path}: {error.message}")
    run = Run(
        id=new_id(IdPrefix.RUN),
        agent_id=spec["agent_id"],
        agent_version_id=spec["agent_version_id"],
        definition_hash=spec["definition_hash"],
        mode="application",
        application_id=parent.application_id,
        application_version_id=parent.application_version_id,
        parent_run_id=parent.id,
        parent_step_id=step.id,
        item_index=index,
        case_key=parent.case_key if index is None else f"{parent.case_key}/{index}",
        memory_mode=step.memory_mode,
        input=args,
        created_by=parent.created_by,
        status="queued",
    )
    db.add(run)
    db.flush()
    job = Job(
        id=new_id(IdPrefix.JOB),
        kind="run",
        payload=dict(run_id=run.id, skills=spec["skills"], parent=parent.id),
    )
    db.add(job)
    return job.id, run.id


async def start_child(engine, work, step, args, index, run_child):
    """Runs the child until it ends; its output, or ChildFailed with its error."""
    with Session(engine) as db, db.begin():
        owned(db, work)
        job_id, run_id = ensure_child(db, work, step, args, index)
    while True:
        with Session(engine) as db, db.begin():
            run = db.get_one(Run, run_id)
            status, output, error = run.status, run.output, run.error
            if status in FINAL:
                break
            claimed = claim_job(db, job_id)
        if claimed is None:
            await asyncio.sleep(1)
            continue
        await run_child(engine, claimed)
    if status == "succeeded":
        return run_id, output
    error = error or {"code": "cancelled", "message": "Child run was cancelled"}
    raise ChildFailed(run_id, error["code"], error["message"])
