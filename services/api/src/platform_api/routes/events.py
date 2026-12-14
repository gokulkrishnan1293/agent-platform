import json
from typing import Annotated

from fastapi import APIRouter, Header, Query
from fastapi.responses import StreamingResponse

from platform_api.deps import Db, Store
from platform_api.errors import ApiError
from platform_api.runs import find_run, page, stream
from platform_core.definitions.common import BlobRef
from platform_core.registry import Deadline, ToolContext
from platform_db.models import RunEvent

router = APIRouter(prefix="/runs/{run_id}/events", tags=["runs"])


@router.get("")
def events(
    run_id: str,
    db: Db,
    last_event_id: Annotated[int, Header(ge=0)] = 0,
    after: int | None = Query(None, ge=0),
):
    find_run(db, run_id)
    if after is not None:
        return page(db, run_id, after)
    engine = db.get_bind()
    db.close()
    return StreamingResponse(
        stream(engine, run_id, last_event_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/{event_id}/payload")
def payload(run_id: str, event_id: str, db: Db, store: Store):
    event = db.get(RunEvent, event_id)
    if not event or event.run_id != run_id:
        raise ApiError(404, "not_found", "Event not found")
    if not event.blob_ref:
        return event.data
    ctx = ToolContext(run_id, store, Deadline.after(10))
    return json.loads(ctx.read_blob(BlobRef(blob_id=event.blob_ref, sha256=event.blob_sha256)))
