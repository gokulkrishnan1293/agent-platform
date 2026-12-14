from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, Text, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, Timestamp, UserRef


class EvalCase(Base):
    """One revision of an eval case (eval-case.schema.json).

    Editing inserts the next revision. Rows never change except `archived_at`, stamped on every revision.
    """

    __tablename__ = "eval_cases"
    __table_args__ = (
        CheckConstraint("source IN ('manual', 'upload', 'playground', 'feedback')", name="source"),
        CheckConstraint("revision >= 1", name="revision_positive"),
        Index("ix_eval_cases_eval_set_id", "eval_set_id"),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    revision: Mapped[int] = mapped_column(Integer, primary_key=True)
    eval_set_id: Mapped[str] = mapped_column(Text, ForeignKey("eval_sets.id"))
    input: Mapped[dict[str, Any]] = mapped_column(JSONB)
    expected: Mapped[dict[str, Any]] = mapped_column(JSONB)
    tags: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    source: Mapped[str] = mapped_column(Text)
    source_ref: Mapped[str | None] = mapped_column(Text)
    """Run id or feedback id the case came from."""
    created_by: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
    archived_at: Mapped[Timestamp | None]
