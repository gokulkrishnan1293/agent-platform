"""Playground feedback: a corrected output for a run, processed by the feedback job (docs/06-memory.md)."""

from fastapi import APIRouter
from jsonschema import Draft202012Validator
from sqlalchemy import select

from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.runs import find_run
from platform_api.schemas.memory import FeedbackIn
from platform_core.definitions.agents import item_collections
from platform_db.models import AgentVersion, Feedback, FeedbackItem
from platform_db.repositories.feedback import submit

router = APIRouter(tags=["feedback"])


@router.post("/runs/{run_id}/feedback", status_code=202)
def correct(run_id: str, body: FeedbackIn, db: Db, user: User):
    run = find_run(db, run_id)
    if run.mode != "playground" or run.status != "succeeded":
        raise ApiError(409, "not_correctable", "only succeeded playground runs take playground feedback")
    definition = run.definition_snapshot or db.get_one(AgentVersion, run.agent_version_id).definition
    error = next(Draft202012Validator(definition["output_schema"]).iter_errors(body.output), None)
    if error:
        raise ApiError(422, "invalid_output", f"{error.json_path}: {error.message}")
    feedback = submit(db, run, body.output, user)
    db.commit()
    return {"feedback_id": feedback.id, "revision": feedback.revision}


def _view(db: Db, feedback: Feedback) -> dict:
    query = select(FeedbackItem).where(FeedbackItem.feedback_id == feedback.id).order_by(FeedbackItem.id)
    items = [
        dict(
            collection=i.collection,
            item_id=i.item_id,
            outcome=i.outcome,
            changed_fields=list(i.changed_fields),
            final_value=i.final_value,
            credited=list(i.credited),
        )
        for i in db.scalars(query)
    ]
    fields = (
        "id",
        "run_id",
        "case_key",
        "revision",
        "status",
        "error",
        "source",
        "received_at",
        "processed_at",
        "application_id",
        "partial",
        "mapped_answer",
    )
    return {k: getattr(feedback, k) for k in fields} | {"items": items}


@router.get("/feedback/{feedback_id}")
def read(feedback_id: str, db: Db):
    feedback = db.get(Feedback, feedback_id)
    if feedback is None:
        raise ApiError(404, "feedback_not_found", f"no feedback {feedback_id}")
    return _view(db, feedback)


@router.get("/runs/{run_id}/feedback")
def latest(run_id: str, db: Db):
    """The run's item collections (name → path) and its newest feedback revision, or null."""
    run = find_run(db, run_id)
    definition = run.definition_snapshot or {}
    if run.agent_version_id:
        definition = db.get_one(AgentVersion, run.agent_version_id).definition
    paths = {n: s.path for n, s in item_collections(definition.get("output_schema") or {}).items()}
    query = select(Feedback).where(Feedback.run_id == run_id).order_by(Feedback.revision.desc())
    feedback = db.scalar(query.limit(1))
    return {"collections": paths, "feedback": _view(db, feedback) if feedback else None}
