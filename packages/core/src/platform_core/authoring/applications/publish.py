"""Publishing an application draft: version checks, then tool versions resolved to exact.

Publishing is ungated (docs/09-applications.md#versions-drafts-and-publishing): the caller requires
`ungated: true`; each pinned agent version already passed its own gate.
"""

import copy
from dataclasses import dataclass
from typing import Any

from platform_core.authoring.applications.catalog import ApplicationCatalog
from platform_core.authoring.publishing import (
    PublishRefused,
    definition_hash,
    resolve_tools,
    version_problems,
)
from platform_core.authoring.validation import DraftReport


@dataclass(frozen=True)
class ApplicationPublishPlan:
    version: str
    definition: dict[str, Any]
    definition_hash: str


def prepare_application_publish(
    draft: dict[str, Any], report: DraftReport, catalog: ApplicationCatalog, version: str, latest: str | None
) -> ApplicationPublishPlan:
    """The version to store, or PublishRefused with every reason. `latest` is the newest published version."""
    problems = [p for p in report.problems if p.severity == "error"] + version_problems(version, latest)
    definition = copy.deepcopy(draft) | {"version": version}
    resolve_tools(definition.get("steps") or [], catalog)
    if problems:
        raise PublishRefused(problems)
    return ApplicationPublishPlan(version, definition, definition_hash(definition))
