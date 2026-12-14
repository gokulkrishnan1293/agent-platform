"""Appends a run's events with a gapless `seq`."""

from typing import Any

from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import RunEvent


class EventWriter:
    def __init__(self, db: Session, run_id: str, next_seq: int = 1) -> None:
        self.db = db
        self.run_id = run_id
        self.next_seq = next_seq

    def write(self, kind: str, data: dict[str, Any], duration_ms: int | None = None) -> RunEvent:
        event = RunEvent(
            id=new_id(IdPrefix.RUN_EVENT),
            run_id=self.run_id,
            seq=self.next_seq,
            kind=kind,
            data=data,
            duration_ms=duration_ms,
        )
        self.db.add(event)
        self.next_seq += 1
        return event
