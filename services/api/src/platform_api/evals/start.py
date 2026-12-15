"""Starting an eval run: snapshot the draft or name a version, then one `eval` run per case."""

from jsonschema import Draft202012Validator
from sqlalchemy.orm import Session

from platform_api.authoring import find_agent_version, find_draft
from platform_api.errors import ApiError
from platform_api.evals.lookup import find_set
from platform_api.runs import snapshot
from platform_api.schemas.evals import EvalRunIn
from platform_core.authoring.publishing import definition_hash
from platform_core.ids import IdPrefix, new_id
from platform_core.models import ModelCatalog
from platform_db.models import Agent, EvalRun
from platform_db.repositories.evals import latest_cases, start_eval_run
from platform_db.repositories.memory import Scope, take_snapshot


def _candidates(definition) -> bool:
    """A frozen snapshot holds candidates only when `recall_memory` may return them."""
    tool = definition.memory.recall_tool if definition.memory else None
    return bool(tool and tool.enabled and tool.include_candidates)


def start(db: Session, models: ModelCatalog, body: EvalRunIn, user: str) -> dict[str, str]:
    eval_set = find_set(db, body.eval_set)
    agent = db.get_one(Agent, eval_set.agent_id)
    cases = latest_cases(db, eval_set.id)
    if not cases:
        raise ApiError(422, "no_cases", f"eval set {eval_set.name} has no cases")
    _, version_id, definition, skills = snapshot(db, models, agent.name, body.version)
    validator = Draft202012Validator(definition.input_schema)
    invalid = [
        {"case": case.id, "message": f"{e.json_path}: {e.message}"}
        for case in cases
        for e in validator.iter_errors(case.input)
    ]
    if invalid:
        raise ApiError(422, "invalid_case", f"case {invalid[0]['case']}: {invalid[0]['message']}", invalid)
    source = find_draft(db, agent) if version_id is None else find_agent_version(db, agent, body.version)
    frozen = definition.to_json()
    eval_run = EvalRun(
        id=new_id(IdPrefix.EVAL_RUN),
        eval_set_id=eval_set.id,
        agent_id=agent.id,
        agent_version_id=version_id,
        definition_hash=source.definition_hash,
        memory_mode=body.memory_mode,
        memory_snapshot=take_snapshot(db, Scope(agent.id, agent.name), _candidates(definition))
        if body.memory_mode == "frozen"
        else None,
        skills=skills,
        concurrency=body.concurrency,
        created_by=user,
    )
    shared = dict(
        agent_id=agent.id,
        agent_version_id=version_id,
        definition_snapshot=None if version_id else frozen,
        definition_hash=definition_hash(frozen),
        memory_mode=body.memory_mode,
        created_by=user,
    )
    start_eval_run(db, eval_run, cases, shared)
    db.commit()
    return {"eval_run_id": eval_run.id}
