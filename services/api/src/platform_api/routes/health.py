"""GET /health: the API is up, and whether the database is reachable and migrated."""

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import Engine

from platform_api.schemas.health import DatabaseStatus, HealthResponse
from platform_db import check_database, get_engine

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
def read_health(response: Response, engine: Annotated[Engine, Depends(get_engine)]) -> HealthResponse:
    database = DatabaseStatus(**asdict(check_database(engine)))
    if not database.ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthResponse(status="ok" if database.ok else "degraded", database=database)
