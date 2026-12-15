"""The event loop uvicorn serves the API on: `uvicorn --loop platform_api.server_loop:new_loop`.

The run event stream LISTENs on a psycopg async connection, which Windows' default Proactor loop cannot run.
uvicorn picks that loop on Windows (unless --reload is on), so we choose instead: a selector loop on Windows,
uvicorn's own choice (uvloop when installed) elsewhere.
"""

import asyncio

from uvicorn.loops.auto import auto_loop_factory

from platform_db.event_loop import loop_factory


def new_loop() -> asyncio.AbstractEventLoop:
    return (loop_factory() or auto_loop_factory())()
