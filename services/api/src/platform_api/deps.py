"""Request dependencies: database session, object store, tool registry and the acting user."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import Engine
from sqlalchemy.orm import Session

import platform_tools
from platform_core.config import get_settings
from platform_core.registry import ToolRegistry
from platform_core.storage import LocalObjectStore, ObjectStore
from platform_db import get_engine

LOCAL_USER = "local"
"""Phase 1 acts as the seeded user; the auth layer in front of the API will pass the real one (docs/12)."""


def get_db(engine: Annotated[Engine, Depends(get_engine)]) -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def get_store() -> ObjectStore:
    return LocalObjectStore(get_settings().blob_dir)


def get_registry() -> ToolRegistry:
    return platform_tools.load()


def get_user() -> str:
    return LOCAL_USER


Db = Annotated[Session, Depends(get_db)]
Store = Annotated[ObjectStore, Depends(get_store)]
Registry = Annotated[ToolRegistry, Depends(get_registry)]
User = Annotated[str, Depends(get_user)]
