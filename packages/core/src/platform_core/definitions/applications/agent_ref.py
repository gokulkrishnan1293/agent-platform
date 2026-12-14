"""The agent version an agent step runs: like a tool step's tool, but always an exact version."""

from platform_core.definitions.common import Contract, Semver, Slug


class AgentRef(Contract):
    name: Slug
    version: Semver
    """A published, not deprecated, version; checked on save, not here."""
