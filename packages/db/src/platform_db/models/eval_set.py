from typing import Any

from sqlalchemy import ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, UserRef


class EvalSet(Base):
    """A named set of eval cases for one agent, with how its outputs are scored (docs/07-evaluation.md)."""

    __tablename__ = "eval_sets"
    __table_args__ = (UniqueConstraint("agent_id", "name"),)

    id: Mapped[TextId]
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    name: Mapped[str] = mapped_column(Text)
    """Unique per agent; the agent's `eval_gate.eval_set` names it."""
    description: Mapped[str | None] = mapped_column(Text)
    scoring: Mapped[dict[str, Any]] = mapped_column(JSONB, server_default="{}")
    created_by: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
