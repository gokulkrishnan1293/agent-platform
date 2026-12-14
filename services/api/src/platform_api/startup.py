"""On startup: register every tool and sync the registry to `tools` (docs/04-tools.md#registry-and-sync)."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import platform_tools
from platform_db import get_engine
from platform_db.repositories.tools import sync_at_startup

log = logging.getLogger("platform_api")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    sync_at_startup(get_engine(), [tool.definition() for tool in platform_tools.load().all()], log)
    yield
