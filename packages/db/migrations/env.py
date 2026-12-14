"""Alembic environment: the URL comes from platform settings, never from alembic.ini.

A caller (the migration tests) may pass its own connection as `config.attributes["connection"]`.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from platform_db import Base, get_engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    given = config.attributes.get("connection")
    if given is not None:
        run_migrations(given)
        return
    with get_engine().connect() as connection:
        run_migrations(connection)


if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported; run against the database.")
run_migrations_online()
