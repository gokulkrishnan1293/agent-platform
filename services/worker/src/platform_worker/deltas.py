"""Model-call deltas to the run's listeners (docs/08-runs-and-events.md#streaming); never stored."""

from functools import partial

from sqlalchemy import func, select

from platform_core.runtime.streaming import Publish


def notify(engine, channels: list[str], payload: str) -> None:
    with engine.begin() as conn:
        for channel in channels:
            conn.execute(select(func.pg_notify(channel, payload)))


def make_publish(engine, work) -> Publish | None:
    """Sends on the run's channel and, for a child run, its workflow run's; None for eval runs."""
    if work.mode == "eval":
        return None
    channels = [work.run_id] + ([work.parent_run_id] if work.parent_run_id else [])
    return partial(notify, engine, channels)
