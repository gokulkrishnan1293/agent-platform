"""Sequential run claims per worker, parallel items within a run."""

import asyncio
import logging
import signal

import httpx

import platform_tools
from platform_core.config import get_settings
from platform_core.models import OktaTokenSource
from platform_core.storage import LocalObjectStore
from platform_db import get_engine
from platform_db.checkpoints import checkpoints
from platform_db.event_loop import loop_factory
from platform_db.repositories.tools import sync_at_startup
from platform_worker.feedback import process_feedback
from platform_worker.maintenance import ensure_maintenance, process_maintenance
from platform_worker.process import process_one
from platform_worker.promotion import process_promotion
from platform_worker.scoring import process_score

log = logging.getLogger("platform_worker")


def stop_on_signals(stop: asyncio.Event) -> None:
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:  # Windows event loops have no signal handlers
            signal.signal(sig, lambda *_: loop.call_soon_threadsafe(stop.set))


async def serve():
    stop = asyncio.Event()
    stop_on_signals(stop)
    engine, settings = get_engine(), get_settings()
    sync_at_startup(engine, [tool.definition() for tool in platform_tools.load().all()], log)
    store = LocalObjectStore(settings.blob_dir)
    with httpx.Client(timeout=10) as client:
        tokens = OktaTokenSource(settings, client)
        while not stop.is_set():
            try:
                async with checkpoints(engine) as saver:
                    ensure_maintenance(engine)
                    log.info("Ready for run, eval, feedback, promotion and maintenance jobs")
                    while not stop.is_set():
                        ran = await process_one(engine, saver, settings, tokens, store)
                        scored = await process_score(engine, settings, tokens, store)
                        learned = await process_feedback(engine, settings, tokens, store)
                        learned = process_promotion(engine) or learned
                        learned = process_maintenance(engine) or learned
                        if not ran and not scored and not learned:
                            await asyncio.sleep(0.5)
            except Exception:
                log.exception("Worker connection failed")
                await asyncio.sleep(2)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    asyncio.run(serve(), loop_factory=loop_factory())


if __name__ == "__main__":
    main()
