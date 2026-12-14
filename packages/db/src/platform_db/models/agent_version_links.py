"""What a published agent version uses, derived at publish: answers "which agents use this tool/skill"."""

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Index, Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base


class AgentVersionTool(Base):
    __tablename__ = "agent_version_tools"
    __table_args__ = (
        ForeignKeyConstraint(["tool_name", "tool_version"], ["tools.name", "tools.version"]),
        Index("ix_agent_version_tools_tool", "tool_name", "tool_version"),
    )

    agent_version_id: Mapped[str] = mapped_column(Text, ForeignKey("agent_versions.id"), primary_key=True)
    tool_name: Mapped[str] = mapped_column(Text, primary_key=True)
    tool_version: Mapped[str] = mapped_column(Text, primary_key=True)


class AgentVersionSkill(Base):
    __tablename__ = "agent_version_skills"

    agent_version_id: Mapped[str] = mapped_column(Text, ForeignKey("agent_versions.id"), primary_key=True)
    skill_version_id: Mapped[str] = mapped_column(
        Text, ForeignKey("skill_versions.id"), primary_key=True, index=True
    )
