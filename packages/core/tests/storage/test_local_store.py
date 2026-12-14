from pathlib import Path

import pytest

from platform_core.storage import LocalObjectStore, ObjectNotFound


def test_put_get_exists(tmp_path: Path) -> None:
    store = LocalObjectStore(tmp_path)
    assert not store.exists("documents/doc_1/meta.json")
    store.put("documents/doc_1/meta.json", b"{}")
    assert store.get("documents/doc_1/meta.json") == b"{}"
    store.put("documents/doc_1/meta.json", b"[]")
    assert store.get("documents/doc_1/meta.json") == b"[]"
    with pytest.raises(ObjectNotFound):
        store.get("documents/doc_2/meta.json")


@pytest.mark.parametrize("key", ["../escape", "/abs/path", "a//b", "a/./b", "a b"])
def test_refuses_keys_outside_the_root(tmp_path: Path, key: str) -> None:
    with pytest.raises(ValueError):
        LocalObjectStore(tmp_path).put(key, b"x")
