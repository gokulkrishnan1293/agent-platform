"""The models the LiteLLM proxy lists (`GET {LLM_BASE_URL}/v1/models`), cached for 5 minutes.

The list is the source of truth for which models exist (decisions/0003). Ids are kept exactly as listed.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from platform_core.config import LlmMode, Settings
from platform_core.models.okta_token import OktaTokenSource

CACHE_S = 300
FAILURE_CACHE_S = 30


@dataclass(frozen=True)
class ModelList:
    available: bool
    models: list[str]
    reason: str | None = None
    """Why there is no list, when `available` is false."""


class ModelCatalog:
    def __init__(self, settings: Settings, client: httpx.Client, clock: Callable[[], float] = time.monotonic):
        self._settings, self._client, self._clock = settings, client, clock
        self._tokens = OktaTokenSource(settings, client, clock)
        self._cached: tuple[float, ModelList] | None = None

    def proxy_mode(self) -> bool:
        return self._settings.llm_mode == LlmMode.PROXY

    def list(self) -> ModelList:
        now = self._clock()
        if self._cached and now < self._cached[0]:
            return self._cached[1]
        result = self._fetch()
        self._cached = (now + (CACHE_S if result.available else FAILURE_CACHE_S), result)
        return result

    def _fetch(self) -> ModelList:
        if not self.proxy_mode():
            return ModelList(False, [], "LLM_MODE=fake: there is no proxy model list; type a model id")
        base = self._settings.llm_base_url
        if not base:
            return ModelList(False, [], "LLM_BASE_URL is not set")
        try:
            headers = {"Authorization": f"Bearer {self._tokens.token()}"} if self._tokens.configured() else {}
            response = self._client.get(f"{base.rstrip('/')}/v1/models", headers=headers)
            response.raise_for_status()
            ids = [str(m["id"]) for m in response.json().get("data", [])]
        except (httpx.HTTPError, ValueError, KeyError) as failed:
            return ModelList(False, [], f"the proxy's model list can't be read: {failed}")
        return ModelList(True, sorted(ids))
