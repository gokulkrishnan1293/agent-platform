"""/skills: create, list, versions, draft save and publish, diff (docs/12-api.md#registry)."""

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Query, status
from sqlalchemy.exc import IntegrityError

from platform_api.authoring import find_skill, find_version, version_out
from platform_api.deps import Db, User
from platform_api.errors import ApiError
from platform_api.schemas.skills import (
    DraftSave,
    SkillCreate,
    SkillDiffOut,
    SkillOut,
    SkillPublish,
    SkillVersionOut,
)
from platform_core.authoring import skill_diff
from platform_db.repositories.skills import (
    create_skill,
    list_skills,
    publish_skill_draft,
    save_skill_draft,
    skill_users,
    skill_versions,
)

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get("", response_model=list[SkillOut])
def read_skills(db: Db) -> list[SkillOut]:
    return [SkillOut.model_validate(asdict(s)) for s in list_skills(db)]


@router.post("", response_model=SkillOut, status_code=status.HTTP_201_CREATED)
def add_skill(body: SkillCreate, db: Db, user: User) -> SkillOut:
    try:
        skill = create_skill(db, body.name, body.description, user)
    except IntegrityError as taken:
        raise ApiError(409, "name_taken", f"a skill named {body.name} already exists") from taken
    if body.body:
        save_skill_draft(db, skill, body.body, None, user)
    db.commit()
    return next(SkillOut.model_validate(asdict(s)) for s in list_skills(db) if s.name == body.name)


@router.get("/{name}/versions", response_model=list[SkillVersionOut])
def read_versions(name: str, db: Db) -> list[SkillVersionOut]:
    skill = find_skill(db, name)
    users = skill_users(db, skill)
    return [version_out(skill, v, users) for v in skill_versions(db, skill)]


@router.get("/{name}/versions/{version}", response_model=SkillVersionOut)
def read_version(name: str, version: str, db: Db) -> SkillVersionOut:
    skill = find_skill(db, name)
    return version_out(skill, find_version(db, skill, version), skill_users(db, skill))


@router.put("/{name}/draft", response_model=SkillVersionOut)
def save_draft(name: str, body: DraftSave, db: Db, user: User) -> SkillVersionOut:
    skill = find_skill(db, name)
    draft = save_skill_draft(db, skill, body.body, body.note, user)
    db.commit()
    return version_out(skill, draft, skill_users(db, skill))


@router.post("/{name}/draft/publish", response_model=SkillVersionOut)
def publish_draft(name: str, body: SkillPublish, db: Db) -> SkillVersionOut:
    skill = find_skill(db, name)
    published = publish_skill_draft(db, skill, body.note)
    if published is None:
        raise ApiError(409, "no_draft", f"skill {name} has no draft to publish")
    db.commit()
    return version_out(skill, published, skill_users(db, skill))


@router.get("/{name}/diff", response_model=SkillDiffOut)
def diff_versions(
    name: str, db: Db, old: Annotated[str, Query(alias="from")], new: Annotated[str, Query(alias="to")]
) -> SkillDiffOut:
    skill = find_skill(db, name)
    before, after = find_version(db, skill, old), find_version(db, skill, new)
    lines = [asdict(line) for line in skill_diff(before.body, after.body)]
    return SkillDiffOut.model_validate(
        {"from_version": before.version, "to_version": after.version, "lines": lines}
    )
