"""Applying a feedback revision: outcomes, corrections, credit, episode review, promotion check."""

from collections import Counter
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.definitions.agents import MemoryPolicy
from platform_core.ids import IdPrefix, new_id
from platform_core.memory import CollectionSettings, Outcome, task_keys
from platform_db.models import Episode, Feedback, FeedbackItem, Job, Memory, Run, RunItem
from platform_db.repositories.feedback.corrections import correction
from platform_db.repositories.feedback.undo import credit, undo
from platform_db.repositories.feedback.work import FeedbackWork
from platform_db.repositories.memory import skill_refs


def _supersede(db: Session, feedback: Feedback) -> bool:
    """True when a newer revision already holds the effects; older processed revisions are undone."""
    query = select(Feedback).where(Feedback.run_id == feedback.run_id, Feedback.status == "processed")
    for other in db.scalars(query.with_for_update()):
        if other.revision > feedback.revision:
            feedback.status = "superseded"
            return True
        undo(db, other)
    return False


def _review(db: Session, run_id: str, counts: dict[str, int]) -> None:
    episode = db.scalar(select(Episode).where(Episode.run_id == run_id))
    if episode:
        episode.review_status, episode.outcome_counts = "reviewed", counts
        memory = db.get_one(Memory, episode.memory_id)
        memory.body = (memory.body or {}) | dict(review_status="reviewed", outcome_counts=counts)


def apply(
    db: Session,
    work: FeedbackWork,
    outcomes: list[Outcome],
    settings: dict[str, CollectionSettings],
    mapped: dict[str, Any] | None = None,
) -> None:
    """`mapped` is the final answer as the policy's mapper translated it, stored with the feedback."""
    feedback = db.get(Feedback, work.feedback_id, with_for_update=True)
    if feedback is None or feedback.status != "queued":
        return
    if mapped is not None:
        feedback.mapped_answer = mapped
    if _supersede(db, feedback):
        return
    run = db.get_one(Run, work.run_id)
    items = {(i.collection, i.index): i for i in db.scalars(select(RunItem).where(RunItem.run_id == run.id))}
    producers = {i.collection: i.producer_step for i in items.values()}
    provenance = dict(
        agent_version=work.version,
        skill_versions=skill_refs(work.definition),
        run_ids=[run.id],
        case_keys=[run.case_key] if run.case_key else [],
        feedback_ids=[feedback.id],
        written_by="feedback_job",
    )
    keys = task_keys(work.definition.memory, run.input)
    base = dict(provenance=provenance, keys=keys, case_key=run.case_key, skills=provenance["skill_versions"])
    for outcome in outcomes:
        item = items.get((outcome.collection, outcome.index)) if outcome.index is not None else None
        used = list(item.memory_used) if item else []
        credit(db, used, outcome.outcome == "confirmed", 1)
        db.add(
            FeedbackItem(
                feedback_id=feedback.id,
                run_id=run.id,
                item_id=item.item_id if item else None,
                collection=outcome.collection,
                outcome=outcome.outcome,
                changed_fields=outcome.changed_fields,
                final_value=outcome.final_value,
                credited=used,
            )
        )
        if outcome.outcome != "confirmed":
            spec = settings[outcome.collection]
            producer = item.producer_step if item else producers.get(outcome.collection)
            db.add(correction(work, outcome, spec, base, item.item_id if item else None, producer))
    _review(db, run.id, dict(Counter(o.outcome for o in outcomes)))
    feedback.status, feedback.processed_at = "processed", datetime.now(UTC)
    db.add(Job(id=new_id(IdPrefix.JOB), kind="promotion", payload=promotion_payload(work)))


def promotion_payload(work: FeedbackWork) -> dict[str, object]:
    policy = work.definition.memory or MemoryPolicy()
    return dict(
        agent_id=work.scope.agent_id,
        agent_name=work.scope.agent_name,
        application_id=work.scope.application_id,
        version=work.version,
        promote_after=policy.promote_after,
        auto_activate=policy.auto_activate,
        demote_margin=policy.demote_margin,
    )
