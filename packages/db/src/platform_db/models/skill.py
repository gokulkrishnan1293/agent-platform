from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, UserRef


class Skill(Base):
    """A named skill; its content lives in `skill_versions`."""

    __tablename__ = "skills"

    id: Mapped[TextId]
    name: Mapped[str] = mapped_column(Text, unique=True)
    description: Mapped[str] = mapped_column(Text, server_default="")
    owner: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
