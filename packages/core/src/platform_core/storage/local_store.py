"""An object store on the local file system, rooted at `BLOB_DIR`."""

import os
import re
import tempfile
from pathlib import Path

from platform_core.storage.object_store import ObjectNotFound

_SEGMENT = re.compile(r"^[A-Za-z0-9_.-]+$")


class LocalObjectStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def _path(self, key: str) -> Path:
        segments = key.split("/")
        if not all(_SEGMENT.match(s) and s not in {".", ".."} for s in segments):
            raise ValueError(f"invalid object key: {key!r}")
        return self.root.joinpath(*segments)

    def put(self, key: str, data: bytes) -> None:
        """Write atomically: a reader sees the old object or the new one, never part of it."""
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, path)

    def get(self, key: str) -> bytes:
        path = self._path(key)
        if not path.is_file():
            raise ObjectNotFound(key)
        return path.read_bytes()

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()
