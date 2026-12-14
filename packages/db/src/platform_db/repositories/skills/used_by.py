"""Which agents use each version of a skill: published agent versions, and agent drafts."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Agent, AgentDraft, AgentVersion, AgentVersionSkill, Skill, SkillVersion


def skill_users(db: Session, skill: Skill) -> dict[str, list[str]]:
    """Skill version (`"3"` or `"draft"`) → `agent@version` handles, sorted."""
    users: dict[str, set[str]] = {}
    published = (
        select(SkillVersion.version, Agent.name, AgentVersion.version)
        .join(AgentVersionSkill, AgentVersionSkill.skill_version_id == SkillVersion.id)
        .join(AgentVersion, AgentVersion.id == AgentVersionSkill.agent_version_id)
        .join(Agent, Agent.id == AgentVersion.agent_id)
        .where(SkillVersion.skill_id == skill.id, Agent.archived_at.is_(None))
    )
    for version, agent, agent_version in db.execute(published):
        users.setdefault(str(version), set()).add(f"{agent}@{agent_version}")
    drafts = select(Agent.name, AgentDraft.definition).join(AgentDraft, AgentDraft.agent_id == Agent.id)
    drafts = drafts.where(Agent.archived_at.is_(None))
    for agent, definition in db.execute(drafts):
        for step in definition.get("steps") or []:
            ref = step.get("skill") if isinstance(step, dict) else None
            if isinstance(ref, dict) and ref.get("name") == skill.name:
                users.setdefault(str(ref.get("version")), set()).add(f"{agent}@draft")
    return {version: sorted(handles) for version, handles in users.items()}
