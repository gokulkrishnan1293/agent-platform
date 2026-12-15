"""The API's event loop: a selector loop on Windows, uvicorn's own choice elsewhere."""

import asyncio
import sys

import pytest
from uvicorn.loops.auto import auto_loop_factory

from platform_api.server_loop import new_loop


def _loop_type(monkeypatch: pytest.MonkeyPatch, platform: str) -> type:
    monkeypatch.setattr(sys, "platform", platform)
    loop = new_loop()
    try:
        return type(loop)
    finally:
        loop.close()


def test_windows_gets_a_selector_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    assert issubclass(_loop_type(monkeypatch, "win32"), asyncio.SelectorEventLoop)


@pytest.mark.skipif(sys.platform == "win32", reason="uvicorn's choice is what this test checks off Windows")
def test_elsewhere_uvicorn_chooses(monkeypatch: pytest.MonkeyPatch) -> None:
    expected = auto_loop_factory()()
    expected.close()
    assert _loop_type(monkeypatch, sys.platform) is type(expected)
