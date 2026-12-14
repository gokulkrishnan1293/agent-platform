"""Feedback: revisions of a run's answer, and the job that diffs them into corrections and credit."""

from platform_db.repositories.feedback.apply import apply, promotion_payload
from platform_db.repositories.feedback.submit import submit
from platform_db.repositories.feedback.work import FeedbackWork, load_work

__all__ = ["FeedbackWork", "apply", "load_work", "promotion_payload", "submit"]
