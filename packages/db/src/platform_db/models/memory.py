from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, Computed, DateTime, Float, ForeignKey, Index, Integer, Text, func
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp

KINDS = "kind IN ('episode', 'correction', 'lesson', 'fact')"
STATUSES = "status IN ('candidate', 'active', 'addressed', 'retired', 'expired')"


class Memory(Base):
    """One memory item of any kind, in one scope (memory-item.schema.json, docs/06-memory.md)."""

    __tablename__ = "memories"
    __table_args__ = (
        CheckConstraint("scope_kind IN ('playground', 'application')", name="scope_kind"),
        CheckConstraint(KINDS, name="kind"),
        CheckConstraint(STATUSES, name="status"),
        Index("ix_memories_tsv", "tsv", postgresql_using="gin"),
        Index("ix_memories_keys", "keys", postgresql_using="gin"),
        Index(
            "ix_memories_agent_id_application_id_kind_signature",
            "agent_id",
            "application_id",
            "kind",
            "signature",
        ),
        Index("ix_memories_agent_id_application_id_text_hash", "agent_id", "application_id", "text_hash"),
        Index(
            "ix_memories_text_trgm", "text", postgresql_using="gin", postgresql_ops={"text": "gin_trgm_ops"}
        ),
    )

    id: Mapped[TextId]
    scope_kind: Mapped[str] = mapped_column(Text)
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    application_id: Mapped[str | None] = mapped_column(Text, ForeignKey("applications.id"))
    kind: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
    text: Mapped[str] = mapped_column(Text)
    body: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    keys: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default="{}")
    signature: Mapped[str | None] = mapped_column(Text)
    case_key: Mapped[str | None] = mapped_column(Text)
    case_count: Mapped[int | None] = mapped_column(Integer)
    confidence: Mapped[float | None] = mapped_column(Float)
    helped: Mapped[int] = mapped_column(Integer, server_default="0")
    hurt: Mapped[int] = mapped_column(Integer, server_default="0")
    uses: Mapped[int] = mapped_column(Integer, server_default="0")
    provenance: Mapped[dict[str, Any]] = mapped_column(JSONB)
    agent_version: Mapped[str] = mapped_column(Text)
    skill_versions: Mapped[list[Any]] = mapped_column(JSONB, server_default="[]")
    addressed_by_version: Mapped[str | None] = mapped_column(Text)
    text_hash: Mapped[str | None] = mapped_column(Text)
    """sha256 of the folded text, for lessons and facts: how `remember` finds exact repeats."""
    flag: Mapped[str | None] = mapped_column(Text)
    """Why a person should look again (e.g. a lesson demoted for hurting more than helping)."""
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[Timestamp | None]
    tsv: Mapped[Any] = mapped_column(TSVECTOR, Computed("to_tsvector('simple', text)", persisted=True))
