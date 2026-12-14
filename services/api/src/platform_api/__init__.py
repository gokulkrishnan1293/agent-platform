"""platform_api: the HTTP API. It validates, writes rows, enqueues jobs and streams events.

It never runs agents; the worker does.
"""

from platform_api.app import create_app

__all__ = ["create_app"]
