from typing import Any

from sqlalchemy import Boolean, Float, ForeignKey, ForeignKeyConstraint, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import Timestamp


class EvalResult(Base):
    """One case of an eval run: its run, and once scored its metrics, diff and pass."""

    __tablename__ = "eval_results"
    __table_args__ = (
        ForeignKeyConstraint(["eval_case_id", "case_revision"], ["eval_cases.id", "eval_cases.revision"]),
    )

    eval_run_id: Mapped[str] = mapped_column(Text, ForeignKey("eval_runs.id"), primary_key=True)
    eval_case_id: Mapped[str] = mapped_column(Text, primary_key=True)
    case_revision: Mapped[int] = mapped_column(Integer)
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"), unique=True)
    released_at: Mapped[Timestamp | None]
    """When the case's run job was queued; null while it waits for a concurrency slot."""
    score: Mapped[float | None] = mapped_column(Float)
    metrics: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    diff: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONB)
    passed: Mapped[bool | None] = mapped_column(Boolean)
    scored_at: Mapped[Timestamp | None]
