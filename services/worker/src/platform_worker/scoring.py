"""Processing one `eval` job: score a finished case run against its expected output."""

import logging

from sqlalchemy.orm import Session

from platform_core.definitions.agents import item_collections
from platform_core.definitions.evals import EvalScoring
from platform_core.evaluation import CaseScore, score_case
from platform_db.repositories.evals import ScoreWork, claim_score, record_score, retry_score
from platform_worker.external import External

log = logging.getLogger(__name__)


async def _score(work: ScoreWork, external: External | None) -> CaseScore:
    """With no external comparators the case is scored as failed: every metric it names is 0."""
    collections = item_collections(work.definition["output_schema"])
    scoring = EvalScoring.model_validate(work.scoring)
    if external is None:
        return await score_case(work.expected, None, scoring, collections, External.unavailable)
    return await score_case(work.expected, work.actual, scoring, collections, external)


async def process_score(engine, settings, tokens, store) -> bool:
    with Session(engine) as db, db.begin():
        work = claim_score(db)
    if not work:
        return False
    try:
        case = await _score(work, External(settings, tokens, store, work.definition.get("model") or {}))
    except Exception as exc:
        log.exception("Scoring case %s failed", work.eval_case_id)
        message = f"{type(exc).__name__}: {exc}"
        with Session(engine) as db, db.begin():
            if retry_score(db, work, message):
                return True
        try:
            case = await _score(work, None)
        except Exception:
            case = CaseScore()
        case.diff = [dict(path="", kind="failed", reason=f"scoring failed: {message}")]
    with Session(engine) as db, db.begin():
        record_score(db, work, case.metrics, case.score, case.diff, case.passed)
    return True
