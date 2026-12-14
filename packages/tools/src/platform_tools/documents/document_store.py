"""Where a split document lives in the object store: `documents/<document_id>/…`."""

import json

from pydantic import BaseModel

from platform_core.definitions.common import BlobRef
from platform_core.registry import ToolError
from platform_core.storage import ObjectNotFound, ObjectStore
from platform_tools.documents.page_models import PageMapEntry


class DocumentMeta(BaseModel):
    document_id: str
    source: BlobRef
    page_count: int


class DocumentStore:
    def __init__(self, store: ObjectStore) -> None:
        self.store = store

    def save(self, meta: DocumentMeta, pages: list[str]) -> None:
        """Pages first, so a document whose meta exists is always complete."""
        for number, text in enumerate(pages, start=1):
            self.store.put(self._page_key(meta.document_id, number), text.encode())
        self.store.put(
            self._key(meta.document_id, "meta.json"), meta.model_dump_json(exclude_none=True).encode()
        )

    def meta(self, document_id: str) -> DocumentMeta:
        try:
            raw = self.store.get(self._key(document_id, "meta.json"))
        except (ObjectNotFound, ValueError):
            raise ToolError("not_found", f"document {document_id} does not exist") from None
        return DocumentMeta.model_validate_json(raw)

    def page_text(self, document_id: str, page: int) -> str:
        meta = self.meta(document_id)
        if not 1 <= page <= meta.page_count:
            message = f"{document_id} has pages 1 to {meta.page_count}, not {page}"
            raise ToolError("not_found", message)
        return self.store.get(self._page_key(document_id, page)).decode()

    def page_map(self, document_id: str) -> list[PageMapEntry] | None:
        """The map a reader agent wrote, if any."""
        key = self._key(document_id, "page_map.json")
        if not self.store.exists(key):
            return None
        return [PageMapEntry.model_validate(entry) for entry in json.loads(self.store.get(key))]

    def _key(self, document_id: str, name: str) -> str:
        return f"documents/{document_id}/{name}"

    def _page_key(self, document_id: str, page: int) -> str:
        return self._key(document_id, f"pages/{page:04d}.txt")
