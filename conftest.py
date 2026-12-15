"""Test setup shared by every package, so the suite runs the same on Linux, macOS and Windows."""

import asyncio
import sys

if sys.platform == "win32":
    # psycopg's async connections cannot use Windows' default Proactor loop (see platform_db.event_loop).
    # Tests start loops in many places (asyncio.run, TestClient), so set the policy once for all of them.
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
