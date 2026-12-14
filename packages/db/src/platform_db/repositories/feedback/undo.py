"""A newer revision replaces an older one's effects: its corrections go, its credit is taken back."""

from sqlalchemy import cast, delete, select, update
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from platform_db.models import Feedback, FeedbackItem, Memory


def credit(db: Session, ids: list[str], confirmed: bool, step: int) -> None:
    if not ids:
        return
    column = Memory.helped if confirmed else Memory.hurt
    db.execute(update(Memory).where(Memory.id.in_(ids)).values({column: column + step}))


def undo(db: Session, old: Feedback) -> None:
    owned = Memory.provenance["feedback_ids"].contains(cast([old.id], JSONB))
    db.execute(delete(Memory).where(Memory.kind == "correction", owned))
    for item in db.scalars(select(FeedbackItem).where(FeedbackItem.feedback_id == old.id)):
        credit(db, list(item.credited), item.outcome == "confirmed", -1)
    old.status = "superseded"
