"""What a consuming system calls: run a pinned agent, send the final answer later; and the feedback view."""

from collections import defaultdict

from fastapi import APIRouter, Query
from fastapi.encoders import jsonable_encoder
from jsonschema import Draft202012Validator
from sqlalchemy import func, select

from platform_api.applications import feedback_row, find_application, find_link, find_target
from platform_api.deps import Db, Models, User
from platform_api.errors import ApiError
from platform_api.runs import create_run, snapshot
from platform_api.schemas.applications import ApplicationRunIn
from platform_core.definitions.feedback import FeedbackPolicy, FeedbackRequest
from platform_db.models import Agent, Feedback, FeedbackItem
from platform_db.repositories.applications import awaiting_feedback
from platform_db.repositories.feedback import RevisionConflict, receive

router = APIRouter(tags=["applications"])


@router.post("/applications/{name}/runs", status_code=202)
def start(name: str, body: ApplicationRunIn, db: Db, models: Models, user: User):
    """Runs the pinned version in the application's memory scope."""
    application = find_application(db, name)
    if application.status != "active":
        raise ApiError(409, "application_paused", f"{application.name} is paused")
    link = find_link(db, application, body.agent)
    prepared = snapshot(db, models, link.agent.name, link.version.version)
    run = create_run(
        db,
        user,
        prepared,
        body.input,
        mode="application",
        application_id=application.id,
        memory_mode=link.row.memory_mode,
        case_key=body.case_key,
    )
    db.commit()
    return {"run_id": run.id, "agent_version": link.version.version}


@router.post("/applications/{name}/feedback", status_code=202)
def send(name: str, body: FeedbackRequest, db: Db, user: User):
    link = find_link(db, find_application(db, name), body.agent)
    run = find_target(db, link, body.case_key, body.run_id)
    raw = link.row.feedback_policy
    policy = FeedbackPolicy.model_validate(raw) if raw else None
    partial = body.partial if body.partial is not None else bool(policy and policy.partial)
    if not partial and (policy is None or policy.mapper is None):
        schema = link.version.definition["output_schema"]
        error = next(Draft202012Validator(schema).iter_errors(body.final_answer), None)
        if error:
            message = f"{error.json_path}: {error.message} (no mapper: send the agent's output contract)"
            raise ApiError(422, "invalid_final_answer", message)
    try:
        feedback = receive(
            db, run, body.final_answer, body.revision, user, source=body.source, partial=partial
        )
    except RevisionConflict as conflict:
        raise ApiError(409, "revision_conflict", str(conflict)) from conflict
    db.commit()
    return {"feedback_id": feedback.id, "run_id": run.id, "revision": feedback.revision}


@router.get("/applications/{name}/feedback")
def recent(name: str, db: Db, limit: int = Query(50, ge=1, le=200)):
    """Recent feedback with outcome counts, and the cases still waiting for feedback."""
    application = find_application(db, name)
    agents = dict(db.execute(select(Agent.id, Agent.name)).all())
    query = select(Feedback).where(Feedback.application_id == application.id)
    rows = list(db.scalars(query.order_by(Feedback.received_at.desc(), Feedback.id.desc()).limit(limit)))
    counts: dict[str, dict[str, int]] = defaultdict(dict)
    tally = select(FeedbackItem.feedback_id, FeedbackItem.outcome, func.count()).where(
        FeedbackItem.feedback_id.in_([f.id for f in rows])
    )
    for feedback_id, outcome, n in db.execute(tally.group_by(FeedbackItem.feedback_id, FeedbackItem.outcome)):
        counts[feedback_id][outcome] = n
    waiting = [
        jsonable_encoder(row | {"agent": agents.get(row.pop("agent_id"))})
        for row in awaiting_feedback(db, application.id)
    ]
    received = [feedback_row(f, agents.get(f.agent_id, ""), counts.get(f.id, {})) for f in rows]
    return {"feedback": received, "awaiting": waiting}
