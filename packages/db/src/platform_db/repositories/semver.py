"""Ordering semver strings, newest last."""


def semver_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))
