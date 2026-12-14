"""A memory scope as stored: the agent and, for application memory, the application."""

from dataclasses import dataclass

from sqlalchemy import ColumnElement, and_

from platform_db.models import Memory


@dataclass(frozen=True)
class Scope:
    agent_id: str
    agent_name: str
    application_id: str | None = None

    @property
    def kind(self) -> str:
        return "playground" if self.application_id is None else "application"

    @property
    def label(self) -> str:
        if self.application_id is None:
            return f"playground/{self.agent_name}"
        return f"app/{self.application_id}/agent/{self.agent_name}"

    def where(self) -> ColumnElement[bool]:
        app = Memory.application_id
        same_app = app.is_(None) if self.application_id is None else app == self.application_id
        return and_(Memory.agent_id == self.agent_id, same_app)
