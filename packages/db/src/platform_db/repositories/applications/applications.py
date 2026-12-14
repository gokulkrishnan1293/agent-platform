"""Applications: create, find by name, list, rename, delete (archive). Archived ones are never found."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Application


def create_application(db: Session, name: str, description: str | None) -> Application:
    application = Application(id=new_id(IdPrefix.APPLICATION), name=name, description=description)
    db.add(application)
    db.flush()
    return application


def get_application(db: Session, name: str) -> Application | None:
    return db.scalar(select(Application).where(Application.name == name, Application.archived_at.is_(None)))


def list_applications(db: Session) -> list[Application]:
    active = select(Application).where(Application.archived_at.is_(None))
    return list(db.scalars(active.order_by(Application.name)))


def archive_application(db: Session, application: Application) -> None:
    """Delete: its runs and feedback calls get 404 from now on; versions, runs and memory are kept."""
    application.archived_at = datetime.now(UTC)
    db.flush()


def rename_application(db: Session, application: Application, name: str) -> None:
    """Only the name changes: versions, runs, memory and feedback follow the id. Caller re-saves the draft."""
    application.name = name
    db.flush()
