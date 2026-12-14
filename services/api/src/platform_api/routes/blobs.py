"""POST /blobs: upload a file, get a blob reference to use in an input (docs/12-api.md#runs)."""

import hashlib

from fastapi import APIRouter, UploadFile, status

from platform_api.deps import Db, Store
from platform_api.errors import ApiError
from platform_api.schemas.blobs import BlobOut
from platform_core.ids import IdPrefix, new_id
from platform_core.storage import blob_key
from platform_db.repositories.blobs import record_blob

MAX_BYTES = 50 * 1024 * 1024

router = APIRouter(prefix="/blobs", tags=["blobs"])


@router.post("", response_model=BlobOut, status_code=status.HTTP_201_CREATED)
def upload_blob(file: UploadFile, db: Db, store: Store) -> BlobOut:
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ApiError(413, "blob_too_large", f"files are limited to {MAX_BYTES // (1024 * 1024)} MB")
    blob_id, sha256 = new_id(IdPrefix.BLOB), hashlib.sha256(data).hexdigest()
    mime = file.content_type or "application/octet-stream"
    store.put(blob_key(blob_id), data)
    record_blob(db, blob_id, blob_key(blob_id), sha256, len(data), mime)
    db.commit()
    return BlobOut(blob_id=blob_id, sha256=sha256, mime=mime, size=len(data))
