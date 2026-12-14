from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import TextId, Timestamp, UserRef


class PlaygroundSession(Base):
    """A playground session: groups a person's runs of one agent in the UI."""

    __tablename__ = "sessions"

    id: Mapped[TextId]
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"))
    created_by: Mapped[UserRef]
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[Timestamp | None]
