"""Fixtures for database tests: a throwaway database, so tests never touch the dev data."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from alembic import command
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from platform_db import alembic_config, get_engine


@pytest.fixture
def scratch_engine() -> Iterator[Engine]:
    """An engine on a new, empty database, dropped after the test."""
    name = f"platform_test_{uuid4().hex[:12]}"
    admin = get_engine().execution_options(isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    engine = create_engine(get_engine().url.set(database=name))
    try:
        yield engine
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))


@pytest.fixture
def migrate(scratch_engine: Engine) -> "Migrate":
    return Migrate(scratch_engine)


class Migrate:
    """Runs Alembic against the scratch database."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def to(self, revision: str, *, down: bool = False) -> None:
        with self.engine.begin() as conn:
            config = alembic_config()
            config.attributes["connection"] = conn
            (command.downgrade if down else command.upgrade)(config, revision)


@pytest.fixture
def db(migrate: Migrate) -> Iterator[Session]:
    """A session on a scratch database migrated to head."""
    migrate.to("head")
    with Session(migrate.engine) as session:
        yield session
