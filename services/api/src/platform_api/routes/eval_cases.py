"""Eval cases: list, add (JSON or a JSONL upload), revise, archive, and save a run as a case."""

from fastapi import APIRouter, Request
from pydantic import ValidationError

from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.evals import case_out, check_cases, find_case, find_set, parse_jsonl
from platform_api.runs import find_run
from platform_api.schemas.evals import CaseIn, RunToCase
from platform_db.models import EvalSet
from platform_db.repositories.evals import NewCase, add_cases, archive_case, latest_cases, revise_case

router = APIRouter(tags=["evals"])


@router.get("/eval-sets/{eval_set_id}/cases")
def list_cases(eval_set_id: str, db: Db):
    row = find_set(db, eval_set_id)
    return [case_out(c, row.name) for c in latest_cases(db, row.id)]


@router.post("/eval-sets/{eval_set_id}/cases", status_code=201)
async def add(eval_set_id: str, request: Request, db: Db, user: User):
    """A JSON body adds one case (`manual`); a multipart `file` adds a JSONL upload (`upload`)."""
    row = find_set(db, eval_set_id)
    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        upload = (await request.form()).get("file")
        if upload is None or isinstance(upload, str):
            raise ApiError(422, "invalid_upload", "send the JSONL file in the form field `file`")
        cases, source = parse_jsonl((await upload.read()).decode("utf-8", errors="replace")), "upload"
    else:
        try:
            cases, source = [CaseIn.model_validate_json(await request.body())], "manual"
        except ValidationError as problem:
            raise ApiError(422, "invalid_request", "the case is not valid", problem.errors()) from None
    check_cases(db, row, cases)
    new = [NewCase(c.input, c.expected, c.tags, source) for c in cases]
    added = add_cases(db, row.id, new, user)
    db.commit()
    return [case_out(c, row.name) for c in added]


@router.put("/eval-cases/{case_id}")
def revise(case_id: str, body: CaseIn, db: Db, user: User):
    current = find_case(db, case_id)
    eval_set = db.get_one(EvalSet, current.eval_set_id)
    check_cases(db, eval_set, [body])
    row = revise_case(db, current, NewCase(body.input, body.expected, body.tags, current.source), user)
    db.commit()
    return case_out(row, eval_set.name)


@router.delete("/eval-cases/{case_id}", status_code=204)
def archive(case_id: str, db: Db):
    archive_case(db, find_case(db, case_id).id)
    db.commit()


@router.post("/runs/{run_id}/to-eval-case", status_code=201)
def run_to_case(run_id: str, body: RunToCase, db: Db, user: User):
    run = find_run(db, run_id)
    eval_set = find_set(db, body.eval_set)
    if run.agent_id != eval_set.agent_id:
        raise ApiError(422, "wrong_agent", "the run and the eval set belong to different agents")
    expected = body.expected if body.expected is not None else run.output
    if expected is None:
        raise ApiError(422, "no_output", "the run has no output; send the expected output")
    case = CaseIn(input=run.input, expected=expected, tags=body.tags)
    check_cases(db, eval_set, [case])
    added = add_cases(db, eval_set.id, [NewCase(run.input, expected, body.tags, "playground", run.id)], user)
    db.commit()
    return case_out(added[0], eval_set.name)
