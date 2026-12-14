"""The `promotion` job: candidate lessons from repeated corrections, and demotion of lessons that hurt."""

from sqlalchemy.orm import Session

from platform_db.repositories.background import claim_kind, settle
from platform_db.repositories.memory import Policy, Scope, promote


def process_promotion(engine) -> bool:
    with Session(engine) as db, db.begin():
        lease = claim_kind(db, "promotion")
        if lease is None:
            return False
        p = lease.payload
        scope = Scope(p["agent_id"], p["agent_name"], p.get("application_id"))
        policy = Policy(p["promote_after"], p["auto_activate"], p["demote_margin"], p["version"])
        promote(db, scope, policy)
        settle(db, lease)
    return True
