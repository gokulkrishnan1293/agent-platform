"""/agents/{name}/eval-sets and /eval-sets/{id}: eval sets with their scoring (docs/12-api.md#evaluation)."""

from fastapi import APIRouter
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from platform_api.authoring import find_agent
from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.evals import eval_run_out, find_set, set_out
from platform_api.schemas.evals import EvalSetIn, EvalSetUpdate
from platform_core.definitions.evals import EvalScoring
from platform_db.repositories.evals import create_set, eval_runs_of_set, eval_sets, latest_cases

router = APIRouter(tags=["evals"])


def _scoring(raw: dict[str, object]) -> dict[str, object]:
    try:
        return EvalScoring.model_validate(raw).to_json()
    except ValidationError as problem:
        raise ApiError(422, "invalid_scoring", "the scoring is not valid", problem.errors()) from None


@router.get("/agents/{name}/eval-sets")
def list_sets(name: str, db: Db):
    return [set_out(db, s, len(latest_cases(db, s.id))) for s in eval_sets(db, find_agent(db, name))]


@router.post("/agents/{name}/eval-sets", status_code=201)
def add_set(name: str, body: EvalSetIn, db: Db, user: User):
    agent = find_agent(db, name)
    try:
        row = create_set(db, agent, body.name, body.description, _scoring(body.scoring), user)
        db.commit()
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"{name} already has an eval set named {body.name}") from taken
    return set_out(db, row, 0)


@router.get("/eval-sets/{eval_set_id}")
def read_set(eval_set_id: str, db: Db):
    row = find_set(db, eval_set_id)
    return set_out(db, row, len(latest_cases(db, row.id)))


@router.put("/eval-sets/{eval_set_id}")
def update_set(eval_set_id: str, body: EvalSetUpdate, db: Db):
    row = find_set(db, eval_set_id)
    row.scoring = _scoring(body.scoring)
    if "description" in body.model_fields_set:
        row.description = body.description
    db.commit()
    return set_out(db, row, len(latest_cases(db, row.id)))


@router.get("/eval-sets/{eval_set_id}/eval-runs")
def list_eval_runs(eval_set_id: str, db: Db):
    return [eval_run_out(db, r, results=False) for r in eval_runs_of_set(db, find_set(db, eval_set_id).id)]
