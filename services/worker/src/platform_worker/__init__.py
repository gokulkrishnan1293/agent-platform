"""Claim and execute queued runs, and score finished eval cases."""

from platform_worker.process import process_one
from platform_worker.scoring import process_score

__all__ = ["process_one", "process_score"]
