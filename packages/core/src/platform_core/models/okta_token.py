"""Okta client-credentials tokens for calls to the LiteLLM proxy, cached until shortly before expiry."""

import time
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from platform_core.config import Settings

REFRESH_MARGIN_S = 60


@dataclass
class _Cached:
    token: str
    expires_at: float


class OktaTokenSource:
    def __init__(self, settings: Settings, client: httpx.Client, clock: Callable[[], float] = time.monotonic):
        self._settings, self._client, self._clock = settings, client, clock
        self._cached: _Cached | None = None

    def configured(self) -> bool:
        s = self._settings
        return bool(s.okta_token_url and s.okta_client_id and s.okta_client_secret)

    def token(self) -> str:
        """A valid access token; raises httpx.HTTPError when Okta refuses or can't be reached."""
        now = self._clock()
        if self._cached and now < self._cached.expires_at - REFRESH_MARGIN_S:
            return self._cached.token
        s = self._settings
        if not (s.okta_token_url and s.okta_client_id and s.okta_client_secret):
            raise ValueError("Okta client credentials are not configured")
        data = {"grant_type": "client_credentials"} | ({"scope": s.okta_scope} if s.okta_scope else {})
        auth = (s.okta_client_id, s.okta_client_secret.get_secret_value())
        response = self._client.post(s.okta_token_url, data=data, auth=auth)
        response.raise_for_status()
        body = response.json()
        self._cached = _Cached(body["access_token"], now + float(body.get("expires_in", 300)))
        return self._cached.token
