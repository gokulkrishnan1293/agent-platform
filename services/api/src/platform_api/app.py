"""FastAPI application factory. Run with `uvicorn platform_api:create_app --factory`."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from platform_api.errors import add_error_handlers
from platform_api.routes import (
    agent_drafts,
    agent_lifecycle,
    agent_versions,
    agents,
    application_drafts,
    application_lifecycle,
    application_memory,
    application_runs,
    application_versions,
    applications,
    blobs,
    eval_cases,
    eval_runs,
    eval_sets,
    events,
    feedback,
    health,
    memory,
    models,
    runs,
    schema_checks,
    sessions,
    skills,
    tools,
)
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
    for module in (
        health,
        tools,
        blobs,
        runs,
        sessions,
        events,
        models,
        skills,
        agents,
        agent_lifecycle,
        agent_drafts,
        agent_versions,
        schema_checks,
        eval_sets,
        eval_cases,
        eval_runs,
        memory,
        feedback,
        applications,
        application_lifecycle,
        application_drafts,
        application_versions,
        application_runs,
        application_memory,
    ):
        app.include_router(module.router)
    return app
