"""Applications: create, find by name, list."""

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
    return db.scalar(select(Application).where(Application.name == name))


def list_applications(db: Session) -> list[Application]:
    return list(db.scalars(select(Application).order_by(Application.name)))
