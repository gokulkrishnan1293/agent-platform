from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp, UserRef


class Agent(Base):
    """A named agent; its definition lives in `agent_drafts` and `agent_versions`."""

    __tablename__ = "agents"

    id: Mapped[TextId]
    name: Mapped[str] = mapped_column(Text, unique=True)
    description: Mapped[str] = mapped_column(Text, server_default="")
    owner: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
    archived_at: Mapped[Timestamp | None]
