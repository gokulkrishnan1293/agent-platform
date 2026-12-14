"""Worker entry point: `python -m platform_worker`.

Registers every tool and syncs the registry to `tools`, then idles until stopped; job claiming is slice 4
(decision 0010).
"""

import logging
import signal
import threading

import platform_tools
from platform_db import check_database, get_engine
from platform_db.repositories.tools import sync_at_startup

log = logging.getLogger("platform_worker")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    health = check_database(get_engine())
    log.info("started; database ok=%s migration=%s", health.ok, health.migration)
    sync_at_startup(get_engine(), [tool.definition() for tool in platform_tools.load().all()], log)
    while not stop.wait(timeout=5):
        pass
    log.info("stopped")


if __name__ == "__main__":
    main()
