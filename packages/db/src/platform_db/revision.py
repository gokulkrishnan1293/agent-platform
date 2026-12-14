"""The Alembic config and the newest migration in this checkout, for health checks and tests."""

from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def alembic_config() -> Config:
    return Config(str(ALEMBIC_INI))


def head_revision() -> str | None:
    """The revision `make migrate` would bring the database to."""
    return ScriptDirectory.from_config(alembic_config()).get_current_head()
