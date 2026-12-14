"""The `feedback` job: map the final answer, diff it with the run's output, then apply the outcomes."""

import logging

from sqlalchemy.orm import Session

from platform_core.definitions.agents import item_collections
from platform_core.memory import diff_output, effective_settings
from platform_core.registry import ToolError
from platform_db.models import Feedback
from platform_db.repositories.background import Lease, claim_kind, settle
from platform_db.repositories.feedback import FeedbackWork, apply, load_work
from platform_worker.external import External
from platform_worker.mapper import MappingFailed, mapped_answer

log = logging.getLogger(__name__)


def _fail(engine, lease: Lease, work: FeedbackWork, exc: Exception) -> None:
    """Retried with backoff, except failures a retry cannot fix (a bad mapping), which fail at once."""
    code = "mapping_failed" if isinstance(exc, MappingFailed | ToolError) else "feedback_failed"
    message = f"{type(exc).__name__}: {exc}"
    if isinstance(exc, MappingFailed):
        lease = Lease(lease.job_id, lease.owner, lease.max_attempts, lease.max_attempts, lease.payload)
    with Session(engine) as db, db.begin():
        if not settle(db, lease, message):
            feedback = db.get_one(Feedback, work.feedback_id)
            feedback.status, feedback.error = "failed", {"code": code, "message": message}


async def process_feedback(engine, settings, tokens, store) -> bool:
    with Session(engine) as db, db.begin():
        lease = claim_kind(db, "feedback")
        work = load_work(db, lease) if lease else None
    if lease is None or work is None:
        return False
    try:
        mapped = await mapped_answer(work, store)
        final = work.final if mapped is None else mapped
        override = work.policy.collections if work.policy else None
        compare = effective_settings(item_collections(work.definition.output_schema), override)
        external = External(settings, tokens, store, work.definition.model.to_json())
        outcomes = await diff_output(work.output, final, compare, external, work.partial)
    except Exception as exc:
        log.exception("Feedback %s failed", work.feedback_id)
        _fail(engine, lease, work, exc)
        return True
    with Session(engine) as db, db.begin():
        apply(db, work, outcomes, compare, mapped)
        settle(db, lease)
    return True
