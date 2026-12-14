"""`maintenance` jobs: each task runs, then queues its next run (docs/08-runs-and-events.md#jobs)."""

import logging

from sqlalchemy.orm import Session

from platform_db.repositories.background import claim_kind, settle
from platform_db.repositories.maintenance import EVERY, TASKS, schedule

log = logging.getLogger(__name__)


def ensure_maintenance(engine) -> None:
    """At worker start: every task has a job waiting, whichever worker added it."""
    for task in TASKS:
        with Session(engine) as db, db.begin():
            schedule(db, task)


def process_maintenance(engine) -> bool:
    with Session(engine) as db, db.begin():
        lease = claim_kind(db, "maintenance")
        if lease is None:
            return False
        task = lease.payload.get("task", "")
        if task not in TASKS:
            settle(db, lease, f"unknown maintenance task {task!r}")
            return True
        changed = TASKS[task](db)
        settle(db, lease)
    if changed:
        log.info("Maintenance %s changed %d rows", task, changed)
    with Session(engine) as db, db.begin():
        schedule(db, task, EVERY)
    return True
