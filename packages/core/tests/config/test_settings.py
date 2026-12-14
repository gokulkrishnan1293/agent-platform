import pytest

from platform_core.config import LlmMode, Settings


def test_defaults_run_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_MODE", raising=False)
    settings = Settings(_env_file=None)
    assert settings.llm_mode is LlmMode.FAKE
    assert settings.database_url.startswith("postgresql+psycopg://")


def test_reads_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_MODE", "proxy")
    monkeypatch.setenv("CORS_ORIGINS", '["http://a", "http://b"]')
    settings = Settings(_env_file=None)
    assert settings.llm_mode is LlmMode.PROXY
    assert settings.cors_origins == ["http://a", "http://b"]
