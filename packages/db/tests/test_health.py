import pytest
from sqlalchemy import create_engine

from platform_db import check_database, get_engine, head_revision


@pytest.mark.db
def test_migrated_database_is_healthy() -> None:
    health = check_database(get_engine())
    assert health.ok, health.error
    assert health.server_version is not None and health.server_version.startswith("16")
    assert health.pgvector_version is not None
    assert health.migration == head_revision()


def test_unreachable_database_reports_not_ok() -> None:
    engine = create_engine(
        "postgresql+psycopg://nobody:x@127.0.0.1:1/none", connect_args={"connect_timeout": 1}
    )
    health = check_database(engine)
    assert not health.ok
    assert health.error == "OperationalError"
