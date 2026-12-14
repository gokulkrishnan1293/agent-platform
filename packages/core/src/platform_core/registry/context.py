"""What a tool may touch while it runs (docs/04-tools.md#writing-a-tool)."""

import hashlib
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from platform_core.definitions.common import BlobRef
from platform_core.registry.errors import ToolError
from platform_core.storage import ObjectNotFound, ObjectStore, blob_key

LogSink = Callable[[str, str, dict[str, Any]], None]
"""Receives (level, message, data) and writes a `log` event."""


@dataclass(frozen=True)
class Deadline:
    at: float
    """time.monotonic() value after which the call has run out of time."""

    @classmethod
    def after(cls, seconds: float) -> "Deadline":
        return cls(time.monotonic() + seconds)

    def remaining(self) -> float:
        return max(0.0, self.at - time.monotonic())


def _drop_log(level: str, message: str, data: dict[str, Any]) -> None:
    """The default sink, for calls made outside a run."""


@dataclass(frozen=True)
class ToolContext:
    run_id: str | None
    store: ObjectStore
    deadline: Deadline
    application_id: str | None = None
    log_sink: LogSink = field(default=_drop_log)

    def log(self, message: str, level: str = "info", **data: Any) -> None:
        self.log_sink(level, message, data)

    def read_blob(self, ref: BlobRef) -> bytes:
        """An uploaded file's bytes, refused if they don't match the reference's checksum."""
        try:
            data = self.store.get(blob_key(ref.blob_id))
        except ObjectNotFound:
            raise ToolError("not_found", f"blob {ref.blob_id} does not exist") from None
        if hashlib.sha256(data).hexdigest() != ref.sha256:
            raise ToolError("checksum_mismatch", f"blob {ref.blob_id} does not match its sha256")
        return data
