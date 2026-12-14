"""Skills: create, find and list (docs/05-skills.md)."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Skill, SkillVersion


@dataclass(frozen=True)
class SkillSummary:
    name: str
    description: str
    owner: str
    created_at: datetime
    latest_version: int | None
    """Newest published version."""
    draft_version: int | None
    versions: list[int]


def create_skill(db: Session, name: str, description: str, user: str) -> Skill:
    skill = Skill(id=new_id(IdPrefix.SKILL), name=name, description=description, owner=user)
    db.add(skill)
    db.flush()
    return skill


def get_skill(db: Session, name: str) -> Skill | None:
    return db.scalar(select(Skill).where(Skill.name == name))


def list_skills(db: Session) -> list[SkillSummary]:
    by_skill: dict[str, list[SkillVersion]] = {}
    for version in db.scalars(select(SkillVersion)):
        by_skill.setdefault(version.skill_id, []).append(version)
    summaries = []
    for skill in db.scalars(select(Skill).order_by(Skill.name)):
        versions = sorted(by_skill.get(skill.id, []), key=lambda v: v.version)
        published = [v.version for v in versions if v.status == "published"]
        drafts = [v.version for v in versions if v.status == "draft"]
        summaries.append(
            SkillSummary(
                name=skill.name,
                description=skill.description,
                owner=skill.owner,
                created_at=skill.created_at,
                latest_version=max(published, default=None),
                draft_version=drafts[0] if drafts else None,
                versions=[v.version for v in versions],
            )
        )
    return summaries
