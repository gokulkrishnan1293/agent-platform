"""FastAPI application factory. Run with `uvicorn platform_api:create_app --factory`."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from platform_api.routes import health
from platform_core.config import get_settings


def create_app() -> FastAPI:
    app = FastAPI(title="agent-platform", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    return app
