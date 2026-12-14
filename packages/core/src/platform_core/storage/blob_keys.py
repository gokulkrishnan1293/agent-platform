"""Where uploaded blobs live in the object store."""


def blob_key(blob_id: str) -> str:
    return f"blobs/{blob_id}"
