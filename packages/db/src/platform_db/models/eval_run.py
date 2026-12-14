from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp, UserRef


class EvalRun(Base):
    """One eval set run against a draft snapshot or a version; each case is a run in mode `eval`."""

    __tablename__ = "eval_runs"
    __table_args__ = (
        CheckConstraint("status IN ('running', 'succeeded', 'failed')", name="status"),
        CheckConstraint("memory_mode IN ('off', 'frozen')", name="memory_mode"),
        CheckConstraint("concurrency >= 1", name="concurrency_positive"),
        Index("ix_eval_runs_eval_set_id_created_at", "eval_set_id", "created_at"),
    )

    id: Mapped[TextId]
    eval_set_id: Mapped[str] = mapped_column(Text, ForeignKey("eval_sets.id"))
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    agent_version_id: Mapped[str | None] = mapped_column(Text, ForeignKey("agent_versions.id"))
    """Null when the draft was evaluated; `definition_hash` then names the snapshot."""
    definition_hash: Mapped[str] = mapped_column(Text)
    memory_mode: Mapped[str] = mapped_column(Text, server_default="off")
    memory_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    skills: Mapped[dict[str, Any]] = mapped_column(JSONB)
    """Skill bodies per step id, frozen at start; each case's run job carries them."""
    concurrency: Mapped[int] = mapped_column(Integer, server_default="4")
    status: Mapped[str] = mapped_column(Text, server_default="running")
    summary: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_by: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
    ended_at: Mapped[Timestamp | None]
