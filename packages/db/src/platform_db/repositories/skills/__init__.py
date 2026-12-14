"""The skills aggregate: skills, their versions (one draft, frozen published ones) and who uses them."""

from platform_db.repositories.skills.skills import SkillSummary, create_skill, get_skill, list_skills
from platform_db.repositories.skills.used_by import skill_users
from platform_db.repositories.skills.versions import (
    publish_skill_draft,
    save_skill_draft,
    skill_version,
    skill_versions,
)

__all__ = [
    "SkillSummary",
    "create_skill",
    "get_skill",
    "list_skills",
    "publish_skill_draft",
    "save_skill_draft",
    "skill_users",
    "skill_version",
    "skill_versions",
]
