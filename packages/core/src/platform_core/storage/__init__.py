"""Object storage behind one interface: a local directory now, S3 later (docs/04-tools.md#storage)."""

from platform_core.storage.blob_keys import blob_key
from platform_core.storage.local_store import LocalObjectStore
from platform_core.storage.object_store import ObjectNotFound, ObjectStore

__all__ = ["LocalObjectStore", "ObjectNotFound", "ObjectStore", "blob_key"]
