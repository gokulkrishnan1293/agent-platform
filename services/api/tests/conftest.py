"""API test fixtures: an app on a scratch database and a temporary object store, with tools synced."""

from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from platform_api import create_app
from platform_api.deps import get_model_catalog, get_store
from platform_core.config import LlmMode, Settings
from platform_core.models import ModelCatalog
from platform_core.storage import LocalObjectStore
from platform_db import alembic_config, get_engine

SAMPLE = Path(__file__).resolve().parents[3] / "data" / "samples" / "er-record-sample.pdf"


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """A client whose app (and startup sync) uses a new migrated database, dropped afterwards."""
    name = f"platform_test_{uuid4().hex[:12]}"
    admin = get_engine().execution_options(isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    engine = create_engine(get_engine().url.set(database=name))
    try:
        with engine.begin() as conn:
            config = alembic_config()
            config.attributes["connection"] = conn
            command.upgrade(config, "head")
        monkeypatch.setattr("platform_api.startup.get_engine", lambda: engine)
        app = create_app()
        app.dependency_overrides[get_engine] = lambda: engine
        app.dependency_overrides[get_store] = lambda: LocalObjectStore(tmp_path)
        fake = Settings(_env_file=None, llm_mode=LlmMode.FAKE)  # type: ignore[call-arg]
        app.dependency_overrides[get_model_catalog] = lambda: ModelCatalog(fake, httpx.Client())
        with TestClient(app) as test_client:
            yield test_client
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
