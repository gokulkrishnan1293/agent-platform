import hashlib
import json

from sqlalchemy import func, select

from platform_core.ids import IdPrefix, new_id
from platform_core.storage import blob_key
from platform_db.models import RunEvent
from platform_db.repositories.blobs import record_blob
from platform_db.repositories.runs.event_writer import EventWriter


def append(db, run, kind, data, step=None, index=None, parent=None, store=None):
    """Called under the job row lock. Commit the event and NOTIFY together."""
    last = db.scalar(select(func.max(RunEvent.seq)).where(RunEvent.run_id == run.id)) or 0
    blob_id = sha = None
    raw = json.dumps(data, ensure_ascii=False).encode()
    if store and len(raw) > 32768:
        blob_id = new_id(IdPrefix.BLOB)
        key = blob_key(blob_id)
        store.put(key, raw)
        sha = hashlib.sha256(raw).hexdigest()
        data = {
            k: v
            for k, v in data.items()
            if k not in ("args", "result", "output", "inputs", "data", "reasoning")
        }
        record_blob(db, blob_id, key, sha, len(raw), "application/json")
    event = EventWriter(db, run.id, last + 1).write(kind, data, data.get("duration_ms"))
    event.step_id, event.item_index, event.parent_id = step, index, parent
    event.blob_ref, event.blob_sha256 = blob_id, sha
    db.execute(select(func.pg_notify(run.id, str(event.seq))))
    return event.id
