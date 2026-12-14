"""`write_episode` after a successful run with memory `on`, in the same transaction that finishes it."""

from platform_core.definitions.agents import AgentDefinition, MemoryPolicy
from platform_db.models import Agent, AgentVersion
from platform_db.repositories.memory import Scope, write_episode
from platform_db.repositories.runs import append

WRITES = ("playground", "application")


def maybe_write_episode(db, run, raw_definition) -> None:
    definition = AgentDefinition.model_validate(raw_definition)
    policy = definition.memory or MemoryPolicy()
    if run.memory_mode != "on" or run.mode not in WRITES or not policy.write_episodes:
        return
    agent = db.get_one(Agent, run.agent_id)
    version = db.get(AgentVersion, run.agent_version_id) if run.agent_version_id else None
    scope = Scope(agent.id, agent.name, run.application_id)
    item = write_episode(db, run, definition, scope, version.version if version else "draft")
    data = dict(scope=scope.label, items=[dict(memory_id=item.id, kind="episode")])
    append(db, run, "memory_write", data, "write_episode")
