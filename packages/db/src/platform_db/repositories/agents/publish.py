"""Storing a published agent version and what it uses (agent_version_tools, agent_version_skills)."""

from sqlalchemy import select, tuple_
from sqlalchemy.orm import Session

from platform_core.authoring.publishing import PublishPlan
from platform_core.ids import IdPrefix, new_id
from platform_db.models import Agent, AgentVersion, AgentVersionSkill, AgentVersionTool, Skill, SkillVersion


def publish_version(
    db: Session, agent: Agent, plan: PublishPlan, note: str | None, user: str, gate_eval_run_id: str | None
) -> AgentVersion:
    """`gate_eval_run_id` is the eval run that met the gate; None records an ungated publish."""
    version = AgentVersion(
        id=new_id(IdPrefix.AGENT_VERSION),
        agent_id=agent.id,
        version=plan.version,
        definition=plan.definition,
        definition_hash=plan.definition_hash,
        note=note,
        published_by=user,
        gate_eval_run_id=gate_eval_run_id,
    )
    db.add(version)
    db.flush()
    db.add_all(
        AgentVersionTool(agent_version_id=version.id, tool_name=name, tool_version=tool_version)
        for name, tool_version in plan.tools
    )
    if plan.skills:
        query = (
            select(SkillVersion.id)
            .join(Skill, Skill.id == SkillVersion.skill_id)
            .where(tuple_(Skill.name, SkillVersion.version).in_(plan.skills))
        )
        db.add_all(
            AgentVersionSkill(agent_version_id=version.id, skill_version_id=sid) for sid in db.scalars(query)
        )
    db.flush()
    db.refresh(version)
    return version
