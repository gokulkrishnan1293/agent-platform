import httpx
from pydantic import SecretStr

from platform_core.config import LlmMode, Settings
from platform_core.models import ModelCatalog


def _settings(**fields: object) -> Settings:
    base = {
        "llm_mode": LlmMode.PROXY,
        "llm_base_url": "https://proxy.test",
        "okta_token_url": "https://okta.test/t",
    }
    base |= {"okta_client_id": "id", "okta_client_secret": SecretStr("secret")}
    return Settings(_env_file=None, **(base | fields))  # type: ignore[call-arg, arg-type]


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def test_lists_models_with_an_okta_token_and_caches_them() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.host == "okta.test":
            return httpx.Response(200, json={"access_token": "tok", "expires_in": 3600})
        assert request.headers["Authorization"] == "Bearer tok"
        return httpx.Response(200, json={"data": [{"id": "bedrock/claude"}, {"id": "gpt-x"}]})

    clock = Clock()
    catalog = ModelCatalog(_settings(), httpx.Client(transport=httpx.MockTransport(handler)), clock)
    assert catalog.list().models == ["bedrock/claude", "gpt-x"]
    assert catalog.list().available and calls == ["/t", "/v1/models"]
    clock.now = 301
    catalog.list()
    assert calls == ["/t", "/v1/models", "/v1/models"]


def test_unreachable_proxy_and_fake_mode_have_no_list() -> None:
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    client = httpx.Client(transport=httpx.MockTransport(down))
    failed = ModelCatalog(_settings(okta_token_url=None), client).list()
    assert not failed.available and "can't be read" in (failed.reason or "")
    fake = ModelCatalog(_settings(llm_mode=LlmMode.FAKE), client).list()
    assert not fake.available and "LLM_MODE=fake" in (fake.reason or "")
