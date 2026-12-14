"""Which published agent versions use a tool (from agent_version_tools)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Agent, AgentVersion, AgentVersionTool


def agents_using(db: Session, name: str | None = None) -> dict[tuple[str, str], list[str]]:
    """(tool name, tool version) → `agent@version` handles, sorted."""
    query = (
        select(AgentVersionTool.tool_name, AgentVersionTool.tool_version, Agent.name, AgentVersion.version)
        .join(AgentVersion, AgentVersion.id == AgentVersionTool.agent_version_id)
        .join(Agent, Agent.id == AgentVersion.agent_id)
        .where(Agent.archived_at.is_(None))
    )
    if name is not None:
        query = query.where(AgentVersionTool.tool_name == name)
    usage: dict[tuple[str, str], list[str]] = {}
    for tool_name, tool_version, agent, agent_version in db.execute(query):
        usage.setdefault((tool_name, tool_version), []).append(f"{agent}@{agent_version}")
    return {key: sorted(handles) for key, handles in usage.items()}
