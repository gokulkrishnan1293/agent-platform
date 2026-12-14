from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId


class User(Base):
    """A person. Phase 1 has one, seeded as `local`; there is no sign-in."""

    __tablename__ = "users"

    id: Mapped[TextId]
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    name: Mapped[str] = mapped_column(Text)
    created_at: Mapped[CreatedAt]
