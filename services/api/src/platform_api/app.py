"""FastAPI application factory. Run with `uvicorn platform_api:create_app --factory`."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from platform_api.errors import add_error_handlers
from platform_api.routes import blobs, health, tools
from platform_api.startup import lifespan
from platform_core.config import get_settings


def create_app() -> FastAPI:
    app = FastAPI(title="agent-platform", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    add_error_handlers(app)
    for module in (health, tools, blobs):
        app.include_router(module.router)
    return app
