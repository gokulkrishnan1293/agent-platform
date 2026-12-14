from sqlalchemy import Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp, UserRef


class Agent(Base):
    """A named agent; its definition lives in `agent_drafts` and `agent_versions`."""

    __tablename__ = "agents"
    __table_args__ = (
        Index("uq_agents_name", "name", unique=True, postgresql_where=text("archived_at IS NULL")),
    )

    id: Mapped[TextId]
    name: Mapped[str] = mapped_column(Text)
    """Unique among agents not archived; a deleted agent's name can be reused."""
    description: Mapped[str] = mapped_column(Text, server_default="")
    owner: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
    archived_at: Mapped[Timestamp | None]
    """Set by delete; archived agents leave every lookup by name."""
