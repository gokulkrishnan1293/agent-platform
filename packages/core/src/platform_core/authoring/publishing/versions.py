"""Semver ordering and the version number proposed at publish (docs/03-agents.md)."""

FIRST_VERSION = "0.1.0"


def semver_key(version: str) -> tuple[int, int, int]:
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


def propose_version(latest: str | None, breaking: bool) -> str:
    """0.1.0 first; then a major bump on a breaking contract change, otherwise a minor bump."""
    if latest is None:
        return FIRST_VERSION
    major, minor, _ = semver_key(latest)
    return f"{major + 1}.0.0" if breaking else f"{major}.{minor + 1}.0"
