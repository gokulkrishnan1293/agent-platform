"""/eval-runs: start, read, compare; /agents/{name}/gate: the draft's gate check (docs/12-api.md)."""

from fastapi import APIRouter

from platform_api.authoring import find_agent, find_draft, gate_check
from platform_api.deps import Db, Models, User
from platform_api.evals import compare, eval_run_out, find_eval_run, start
from platform_api.schemas.evals import EvalRunIn

router = APIRouter(tags=["evals"])


@router.post("/eval-runs", status_code=202)
def start_eval_run(body: EvalRunIn, db: Db, models: Models, user: User):
    return start(db, models, body, user)


@router.get("/eval-runs/compare")
def compare_eval_runs(a: str, b: str, db: Db):
    return compare(db, find_eval_run(db, a), find_eval_run(db, b))


@router.get("/eval-runs/{eval_run_id}")
def read_eval_run(eval_run_id: str, db: Db):
    return eval_run_out(db, find_eval_run(db, eval_run_id))


@router.get("/agents/{name}/gate")
def read_gate(name: str, db: Db):
    agent = find_agent(db, name)
    return gate_check(db, agent, find_draft(db, agent))
