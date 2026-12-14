"""Skill versions: the editable draft and the frozen published ones."""

import hashlib
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Skill, SkillVersion


def skill_versions(db: Session, skill: Skill) -> list[SkillVersion]:
    """Newest first; the draft, when there is one, is the newest."""
    query = select(SkillVersion).where(SkillVersion.skill_id == skill.id)
    return list(db.scalars(query.order_by(SkillVersion.version.desc())))


def skill_version(db: Session, skill: Skill, version: int | Literal["draft"]) -> SkillVersion | None:
    query = select(SkillVersion).where(SkillVersion.skill_id == skill.id)
    if version == "draft":
        return db.scalar(query.where(SkillVersion.status == "draft"))
    return db.scalar(query.where(SkillVersion.version == version))


def save_skill_draft(db: Session, skill: Skill, body: str, note: str | None, user: str) -> SkillVersion:
    """Update the draft, or start one numbered after the newest version."""
    draft = skill_version(db, skill, "draft")
    if draft is None:
        newest = db.scalar(select(func.max(SkillVersion.version)).where(SkillVersion.skill_id == skill.id))
        draft = SkillVersion(
            id=new_id(IdPrefix.SKILL_VERSION),
            skill_id=skill.id,
            version=(newest or 0) + 1,
            status="draft",
            created_by=user,
        )
        db.add(draft)
    draft.body, draft.note = body, note
    draft.sha256 = hashlib.sha256(body.encode()).hexdigest()
    db.flush()
    return draft


def publish_skill_draft(db: Session, skill: Skill, note: str | None) -> SkillVersion | None:
    """Freeze the draft as a published version; None when there is no draft."""
    draft = skill_version(db, skill, "draft")
    if draft is None:
        return None
    draft.status, draft.published_at = "published", func.now()  # type: ignore[assignment]
    if note is not None:
        draft.note = note
    db.flush()
    db.refresh(draft)
    return draft
