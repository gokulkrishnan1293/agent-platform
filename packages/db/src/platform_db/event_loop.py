"""The event loop async database code runs on.

psycopg's async connections cannot use the Proactor loop that Windows picks by default, so on Windows we
run on a selector loop instead. Elsewhere the default loop is already a selector loop.
"""

import asyncio
import sys
from collections.abc import Callable


def loop_factory() -> Callable[[], asyncio.AbstractEventLoop] | None:
    """For `asyncio.run(..., loop_factory=...)`: a selector loop on Windows, the default elsewhere."""
    return asyncio.SelectorEventLoop if sys.platform == "win32" else None
