from sqlalchemy import BigInteger, CheckConstraint, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId


class Blob(Base):
    """A stored file or large payload: bytes in the object store at `uri`, checksum in the row."""

    __tablename__ = "blobs"
    __table_args__ = (CheckConstraint("size >= 0", name="size_non_negative"),)

    id: Mapped[TextId]
    uri: Mapped[str] = mapped_column(Text)
    """Object store key, e.g. `blobs/blb_…`."""
    sha256: Mapped[str] = mapped_column(Text)
    size: Mapped[int] = mapped_column(BigInteger)
    mime: Mapped[str] = mapped_column(Text)
    created_at: Mapped[CreatedAt]
    ref_count: Mapped[int] = mapped_column(Integer, server_default="0")
