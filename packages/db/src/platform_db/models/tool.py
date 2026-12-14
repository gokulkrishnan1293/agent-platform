from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, Text, func, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base


class Tool(Base):
    """A tool version synced from code (contract: tool-definition.schema.json). Never deleted."""

    __tablename__ = "tools"
    __table_args__ = (
        CheckConstraint("side_effects IN ('none', 'external')", name="side_effects"),
        CheckConstraint("status IN ('active', 'deprecated', 'missing')", name="status"),
    )

    name: Mapped[str] = mapped_column(Text, primary_key=True)
    version: Mapped[str] = mapped_column(Text, primary_key=True)
    description: Mapped[str] = mapped_column(Text)
    tags: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    side_effects: Mapped[str] = mapped_column(Text, server_default="none")
    input_schema: Mapped[dict[str, Any]] = mapped_column(JSONB)
    output_schema: Mapped[dict[str, Any]] = mapped_column(JSONB)
    code_hash: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text)
    code_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    """Set when sync saw a different code_hash for this same name@version."""
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
