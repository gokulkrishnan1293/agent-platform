"""The blobs aggregate: one row per stored file; the bytes are in the object store."""

from sqlalchemy.orm import Session

from platform_db.models import Blob


def record_blob(db: Session, blob_id: str, uri: str, sha256: str, size: int, mime: str) -> Blob:
    blob = Blob(id=blob_id, uri=uri, sha256=sha256, size=size, mime=mime)
    db.add(blob)
    db.flush()
    return blob
