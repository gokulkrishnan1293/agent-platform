"""Published application versions and the live one. Immutable apart from status (a trigger enforces it)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.authoring.applications import ApplicationPublishPlan
from platform_core.ids import IdPrefix, new_id
from platform_db.models import Agent, AgentVersion, Application, ApplicationVersion
from platform_db.repositories.applications.links import link_agent
from platform_db.repositories.semver import semver_key


def application_versions(db: Session, application: Application) -> list[ApplicationVersion]:
    """Newest first."""
    rows = db.scalars(select(ApplicationVersion).where(ApplicationVersion.application_id == application.id))
    return sorted(rows, key=lambda v: semver_key(v.version), reverse=True)


def application_version(db: Session, application: Application, version: str) -> ApplicationVersion | None:
    query = select(ApplicationVersion).where(
        ApplicationVersion.application_id == application.id, ApplicationVersion.version == version
    )
    return db.scalar(query)


def live_version(db: Session, application: Application) -> ApplicationVersion | None:
    return db.get(ApplicationVersion, application.live_version_id) if application.live_version_id else None


def publish_application_version(
    db: Session, application: Application, plan: ApplicationPublishPlan, note: str | None, user: str
) -> ApplicationVersion:
    version = ApplicationVersion(
        id=new_id(IdPrefix.APPLICATION_VERSION),
        application_id=application.id,
        version=plan.version,
        definition=plan.definition,
        definition_hash=plan.definition_hash,
        note=note,
        published_by=user,
    )
    db.add(version)
    db.flush()
    db.refresh(version)
    return version


def make_live(db: Session, application: Application, version: ApplicationVersion) -> None:
    """Runs use this version from now on; for each agent step, the application's record of that agent
    takes the step's pin, memory mode and policy. Records of agents the version no longer runs are kept, so
    their memory stays readable and feedback for their earlier runs still lands.
    """
    for step in version.definition["steps"]:
        if step["type"] != "agent":
            continue
        agent, pinned = _pinned(db, step["agent"]["name"], step["agent"]["version"])
        link_agent(db, application, agent, pinned, step.get("memory_mode", "on"), step.get("feedback_policy"))
    application.live_version_id = version.id
    db.flush()


def _pinned(db: Session, name: str, version: str) -> tuple[Agent, AgentVersion]:
    query = (
        select(Agent, AgentVersion)
        .join(AgentVersion, AgentVersion.agent_id == Agent.id)
        .where(Agent.name == name, Agent.archived_at.is_(None), AgentVersion.version == version)
    )
    found = db.execute(query).first()
    if found is None:
        raise LookupError(f"{name}@{version} no longer exists")
    return found[0], found[1]
