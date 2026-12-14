from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp, UserRef


class SkillVersion(Base):
    """One numbered version of a skill (contract: skill-version.schema.json).

    At most one draft per skill. A trigger refuses updates and deletes of published rows.
    """

    __tablename__ = "skill_versions"
    __table_args__ = (
        UniqueConstraint("skill_id", "version"),
        CheckConstraint("status IN ('draft', 'published')", name="status"),
        CheckConstraint("version >= 1", name="version_positive"),
        CheckConstraint(
            "(status = 'published') = (published_at IS NOT NULL)", name="published_at_iff_published"
        ),
        Index(
            "uq_skill_versions_one_draft", "skill_id", unique=True, postgresql_where=text("status = 'draft'")
        ),
    )

    id: Mapped[TextId]
    skill_id: Mapped[str] = mapped_column(Text, ForeignKey("skills.id"))
    version: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(Text)
    body: Mapped[str] = mapped_column(Text)
    sha256: Mapped[str] = mapped_column(Text)
    note: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[UserRef]
    created_at: Mapped[CreatedAt]
    published_at: Mapped[Timestamp | None]
