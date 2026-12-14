from typing import Any

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp, UserRef

STATUSES = "status IN ('queued', 'processed', 'superseded', 'failed')"


class Feedback(Base):
    """A final answer for one run, in revisions; the newest processed revision holds the effects."""

    __tablename__ = "feedback"
    __table_args__ = (
        UniqueConstraint("run_id", "revision"),
        CheckConstraint(STATUSES, name="status"),
        CheckConstraint("revision >= 1", name="revision_positive"),
        Index("ix_feedback_application_id_received_at", "application_id", "received_at"),
    )

    id: Mapped[TextId]
    application_id: Mapped[str | None] = mapped_column(Text, ForeignKey("applications.id"))
    """Null for playground feedback."""
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    case_key: Mapped[str | None] = mapped_column(Text)
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"))
    revision: Mapped[int] = mapped_column(Integer)
    final_answer: Mapped[dict[str, Any]] = mapped_column(JSONB)
    mapped_answer: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    source: Mapped[str | None] = mapped_column(Text)
    partial: Mapped[bool] = mapped_column(Boolean, server_default="false")
    status: Mapped[str] = mapped_column(Text, server_default="queued")
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_by: Mapped[UserRef]
    received_at: Mapped[CreatedAt]
    processed_at: Mapped[Timestamp | None]
