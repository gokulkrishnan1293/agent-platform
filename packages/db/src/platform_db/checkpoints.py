"""LangGraph owns its tables in a separate schema, outside Alembic."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg import AsyncConnection
from psycopg.rows import dict_row
from sqlalchemy import Engine


@asynccontextmanager
async def checkpoints(engine: Engine) -> AsyncIterator[AsyncPostgresSaver]:
    """Open once per worker. Serialize setup across workers starting together."""
    url = engine.url.set(drivername="postgresql").render_as_string(hide_password=False)
    async with await AsyncConnection.connect(
        url, autocommit=True, prepare_threshold=0, row_factory=dict_row
    ) as conn:
        await conn.execute("SELECT pg_advisory_lock(hashtext('platform.checkpoints'))")
        await conn.execute("CREATE SCHEMA IF NOT EXISTS checkpoints")
        await conn.execute("SET search_path TO checkpoints")
        saver = AsyncPostgresSaver(conn)
        await saver.setup()
        await conn.execute("SELECT pg_advisory_unlock(hashtext('platform.checkpoints'))")
        yield saver
