"""The `feedback` job: diff the run's output with the final answer, then apply the outcomes."""

import logging

from sqlalchemy.orm import Session

from platform_core.definitions.agents import item_collections
from platform_core.memory import diff_output, effective_settings
from platform_db.models import Feedback
from platform_db.repositories.background import claim_kind, settle
from platform_db.repositories.feedback import apply, load_work
from platform_worker.external import External

log = logging.getLogger(__name__)


async def process_feedback(engine, settings, tokens, store) -> bool:
    with Session(engine) as db, db.begin():
        lease = claim_kind(db, "feedback")
        work = load_work(db, lease) if lease else None
    if lease is None or work is None:
        return False
    try:
        compare = effective_settings(item_collections(work.definition.output_schema))
        external = External(settings, tokens, store, work.definition.model.to_json())
        outcomes = await diff_output(work.output, work.final, compare, external, work.partial)
    except Exception as exc:
        log.exception("Feedback %s failed", work.feedback_id)
        message = f"{type(exc).__name__}: {exc}"
        with Session(engine) as db, db.begin():
            if not settle(db, lease, message):
                feedback = db.get_one(Feedback, work.feedback_id)
                feedback.status, feedback.error = "failed", {"code": "feedback_failed", "message": message}
        return True
    with Session(engine) as db, db.begin():
        apply(db, work, outcomes, compare)
        settle(db, lease)
    return True
