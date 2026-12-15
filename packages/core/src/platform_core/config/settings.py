"""Settings shared by the API, the worker and the tools.

Names match `.env.example`; see docs/02-architecture.md#local-development.
"""

from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class LlmMode(StrEnum):
    PROXY = "proxy"
    FAKE = "fake"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://platform:platform@localhost:5432/platform"
    llm_mode: LlmMode = LlmMode.FAKE
    llm_base_url: str | None = None
    okta_token_url: str | None = None
    okta_client_id: str | None = None
    okta_client_secret: SecretStr | None = None
    okta_scope: str | None = None
    model_streaming: bool = True
    """Stream model calls and send deltas (docs/08-runs-and-events.md#streaming); false calls with ainvoke."""
    blob_dir: Path = Path("var/blobs")
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    """The process-wide settings, read once."""
    return Settings()
