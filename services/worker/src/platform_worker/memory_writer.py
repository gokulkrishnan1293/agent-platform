"""`remember` for one run: who is writing, and the write in its own transaction."""

from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition, RememberTool
from platform_core.runtime.memory_tools import Save
from platform_db.models import AgentVersion, Run
from platform_db.repositories.memory import Scope, Writer, remember, skill_refs
from platform_worker.run_items import loaded


def writer(engine, work, definition: AgentDefinition, scope: Scope, keys: dict, policy: RememberTool) -> Save:
    skills = skill_refs(definition)

    async def save(text: str, kind: str, same_as: str | None, step: str) -> dict:
        with Session(engine) as db, db.begin():
            run = db.get_one(Run, work.run_id)
            version = db.get(AgentVersion, run.agent_version_id) if run.agent_version_id else None
            w = Writer(
                scope=scope,
                keys=keys,
                run_id=run.id,
                case_key=run.case_key or run.id,
                agent_version=version.version if version else "draft",
                skill_versions=skills,
                given=loaded(db, run.id),
                policy=policy,
            )
            return remember(db, w, text, kind, same_as, step)

    return save
