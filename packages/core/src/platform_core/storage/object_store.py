"""The object store interface every backend implements."""

from typing import Protocol


class ObjectNotFound(KeyError):
    """No object is stored under the key."""


class ObjectStore(Protocol):
    """Bytes by key. Keys are relative, slash-separated paths such as `documents/doc_…/meta.json`."""

    def put(self, key: str, data: bytes) -> None: ...

    def get(self, key: str) -> bytes:
        """The object's bytes; raises ObjectNotFound."""
        ...

    def exists(self, key: str) -> bool: ...
