import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from platform_api import create_app
from platform_db import get_engine, head_revision


@pytest.mark.db
def test_health_reports_database() -> None:
    body = TestClient(create_app()).get("/health").json()
    assert body["status"] == "ok"
    assert body["database"]["ok"] is True
    assert body["database"]["migration"] == head_revision()


def test_health_is_503_when_database_is_down() -> None:
    app = create_app()
    down = create_engine(
        "postgresql+psycopg://nobody:x@127.0.0.1:1/none", connect_args={"connect_timeout": 1}
    )
    app.dependency_overrides[get_engine] = lambda: down
    response = TestClient(app).get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
