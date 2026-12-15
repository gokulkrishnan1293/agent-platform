import json

from fastapi.encoders import jsonable_encoder
from psycopg import AsyncConnection, sql
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from platform_db.models import Run, RunEvent


def page(db, run_id, after):
    rows = db.scalars(
        select(RunEvent)
        .where(RunEvent.run_id == run_id, RunEvent.seq > after)
        .order_by(RunEvent.seq)
        .limit(250)
    )
    events = []
    for row in rows:
        event = jsonable_encoder(row, exclude_none=True, exclude={"blob_ref", "blob_sha256"})
        if row.blob_ref:
            event["blob"] = {"blob_id": row.blob_ref, "sha256": row.blob_sha256}
        events.append(event)
    return events


def batch(engine, run_id, after):
    with Session(engine) as db:
        done = db.get_one(Run, run_id).status not in ("queued", "running")
        return done, page(db, run_id, after)


async def stream(engine, run_id, after):
    """Events from Postgres in seq order; deltas (JSON NOTIFY payloads) forwarded on arrival, never stored."""
    url = engine.url.set(drivername="postgresql").render_as_string(hide_password=False)
    async with await AsyncConnection.connect(url, autocommit=True) as conn:
        await conn.execute(sql.SQL("LISTEN {}").format(sql.Identifier(run_id)))
        while True:
            done, events = await run_in_threadpool(batch, engine, run_id, after)
            for event in events:
                after = event["seq"]
                yield f"id: {after}\nevent: {event['kind']}\ndata: {json.dumps(event)}\n\n"
            if len(events) == 250:
                continue
            if done:
                yield "event: done\ndata: {}\n\n"
                return
            heard = False
            async for note in conn.notifies(timeout=3):
                heard = True
                if not note.payload.startswith("{"):
                    break  # a new event's seq: read it from Postgres
                yield f"event: delta\ndata: {note.payload}\n\n"
            if not heard:
                yield ": keepalive\n\n"
