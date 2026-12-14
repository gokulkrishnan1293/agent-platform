"""The eval scores a version must reach before it can be published."""

from platform_core.definitions.common import Contract


class EvalGate(Contract):
    eval_set: str
    min: dict[str, float] | None = None
    """Metric name → minimum, e.g. `f1.diagnoses: 0.85`."""
    no_worse_than_published: bool = True
