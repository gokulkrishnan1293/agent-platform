"""The full view of one application: live version, draft summary, linked agents and candidates to review."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_api.applications.views import application_view, link_view
from platform_db.models import Application, Memory
from platform_db.repositories.applications import get_application_draft, links_of, live_version


def application_detail(db: Session, application: Application) -> dict:
    waiting = select(Memory.agent_id, func.count()).where(
        Memory.application_id == application.id, Memory.status == "candidate"
    )
    counts = dict(db.execute(waiting.group_by(Memory.agent_id)).all())
    links = [link_view(k, counts.get(k.agent.id, 0)) for k in links_of(db, application.id)]
    draft = get_application_draft(db, application)
    return application_view(application, links, live_version(db, application), draft)
