"""Finding a skill and one of its versions for the /skills routes, with 404s in the API's error shape."""

from sqlalchemy.orm import Session

from platform_api.errors import ApiError
from platform_api.schemas.skills import SkillVersionOut
from platform_db.models import Skill, SkillVersion
from platform_db.repositories.skills import get_skill, skill_version


def find_skill(db: Session, name: str) -> Skill:
    skill = get_skill(db, name)
    if skill is None:
        raise ApiError(404, "skill_not_found", f"no skill named {name}")
    return skill


def find_version(db: Session, skill: Skill, version: str) -> SkillVersion:
    """`version` is a number or `draft`."""
    if version != "draft" and not version.isdigit():
        raise ApiError(422, "invalid_request", f"{version} is not a skill version (a number or draft)")
    found = skill_version(db, skill, "draft" if version == "draft" else int(version))
    if found is None:
        raise ApiError(404, "skill_version_not_found", f"skill {skill.name} has no version {version}")
    return found


def version_out(skill: Skill, version: SkillVersion, users: dict[str, list[str]]) -> SkillVersionOut:
    key = "draft" if version.status == "draft" else str(version.version)
    fields = {name: getattr(version, name) for name in SkillVersionOut.model_fields if hasattr(version, name)}
    return SkillVersionOut.model_validate(fields | {"skill": skill.name, "used_by": users.get(key, [])})
