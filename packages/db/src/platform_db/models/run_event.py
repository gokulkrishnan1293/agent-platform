from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import TextId

KINDS = (
    "run_started", "run_finished", "step_started", "step_finished", "model_call", "tool_call",
    "memory_read", "memory_write", "validation", "log", "error",
)  # fmt: skip


class RunEvent(Base):
    """One event of a run, gapless `seq` per run (run-event.schema.json)."""

    __tablename__ = "run_events"
    __table_args__ = (
        UniqueConstraint("run_id", "seq"),
        CheckConstraint(f"kind IN ({', '.join(repr(k) for k in KINDS)})", name="kind"),
        CheckConstraint("seq >= 1", name="seq_positive"),
        Index(
            "ix_run_events_tool_call_tool_ts",
            text("(data ->> 'tool')"),
            "ts",
            postgresql_where=text("kind = 'tool_call'"),
        ),
    )

    id: Mapped[TextId]
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"))
    seq: Mapped[int] = mapped_column(Integer)
    parent_id: Mapped[str | None] = mapped_column(Text)
    step_id: Mapped[str | None] = mapped_column(Text)
    item_index: Mapped[int | None] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(Text)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB)
    blob_ref: Mapped[str | None] = mapped_column(Text, ForeignKey("blobs.id"))
    blob_sha256: Mapped[str | None] = mapped_column(Text)
