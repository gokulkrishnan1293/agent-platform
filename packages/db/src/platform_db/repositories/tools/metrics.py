"""Call metrics per tool name from `tool_call` events: 7-day calls, p50, error rate, degraded (last hour)."""

from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.orm import Session

DEGRADED_ERROR_RATE = 0.2
DEGRADED_MIN_CALLS = 5

_METRICS = text("""
    SELECT data ->> 'tool' AS tool,
           count(*) AS calls,
           count(*) FILTER (WHERE data ->> 'status' = 'error') AS errors,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY duration_ms) AS p50_ms,
           count(*) FILTER (WHERE ts > now() - interval '1 hour') AS calls_1h,
           count(*) FILTER (WHERE ts > now() - interval '1 hour' AND data ->> 'status' = 'error') AS errors_1h
    FROM run_events
    WHERE kind = 'tool_call' AND ts > now() - interval '7 days'
    GROUP BY data ->> 'tool'
""")


@dataclass(frozen=True)
class ToolMetrics:
    calls_7d: int = 0
    p50_ms: float | None = None
    error_rate: float | None = None
    degraded: bool = False


def tool_metrics(db: Session) -> dict[str, ToolMetrics]:
    metrics = {}
    for row in db.execute(_METRICS):
        hour_rate = row.errors_1h / row.calls_1h if row.calls_1h else 0.0
        metrics[row.tool] = ToolMetrics(
            calls_7d=row.calls,
            p50_ms=row.p50_ms,
            error_rate=row.errors / row.calls,
            degraded=row.calls_1h >= DEGRADED_MIN_CALLS and hour_rate > DEGRADED_ERROR_RATE,
        )
    return metrics
