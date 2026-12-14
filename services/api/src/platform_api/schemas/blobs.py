"""Response model for POST /blobs: a blob reference (common.schema.json#/$defs/blob_ref)."""

from pydantic import BaseModel


class BlobOut(BaseModel):
    blob_id: str
    sha256: str
    mime: str
    size: int
