from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, UserRef


class AgentVersion(Base):
    """A published, immutable agent definition. A trigger lets only `status` change and refuses deletes."""

    __tablename__ = "agent_versions"
    __table_args__ = (
        UniqueConstraint("agent_id", "version"),
        CheckConstraint("status IN ('published', 'deprecated')", name="status"),
    )

    id: Mapped[TextId]
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    version: Mapped[str] = mapped_column(Text)
    """Semver."""
    definition: Mapped[dict[str, Any]] = mapped_column(JSONB)
    """With tool versions resolved to exact semver."""
    definition_hash: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default="published")
    note: Mapped[str | None] = mapped_column(Text)
    """What changed, written at publish."""
    published_by: Mapped[UserRef]
    published_at: Mapped[CreatedAt]
    gate_eval_run_id: Mapped[str | None] = mapped_column(Text, ForeignKey("eval_runs.id", use_alter=True))
    """The eval run that passed the gate; null when published ungated."""
