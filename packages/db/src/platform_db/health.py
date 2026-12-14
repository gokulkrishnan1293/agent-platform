"""Database health: reachable, server version, pgvector, and the applied migration."""

from dataclasses import dataclass

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError


@dataclass(frozen=True)
class DatabaseHealth:
    ok: bool
    server_version: str | None = None
    pgvector_version: str | None = None
    migration: str | None = None
    error: str | None = None


def check_database(engine: Engine) -> DatabaseHealth:
    try:
        with engine.connect() as conn:
            server = conn.execute(text("SHOW server_version")).scalar()
            vector = conn.execute(
                text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
            ).scalar()
            has_alembic = conn.execute(text("SELECT to_regclass('alembic_version')")).scalar()
            migration = (
                conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
                if has_alembic
                else None
            )
    except SQLAlchemyError as exc:
        return DatabaseHealth(ok=False, error=type(exc).__name__)
    return DatabaseHealth(ok=True, server_version=server, pgvector_version=vector, migration=migration)
