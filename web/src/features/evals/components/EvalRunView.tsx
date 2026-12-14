import { formatMs, formatPercent } from '../../../lib/format';
import { useEvalRun } from '../hooks/useEvals';
import { MetricBars } from './MetricBars';
import { ResultsTable } from './ResultsTable';

/** One eval run: summary metrics as bars, usage, and the per-case results. */
export function EvalRunView({ id, minimums }: { id: string; minimums?: Record<string, number | null> }) {
  const run = useEvalRun(id);
  if (!run.data) return <p className="text-sm text-muted">{run.error?.message ?? 'Loading eval run…'}</p>;
  const { summary, progress } = run.data;
  return (
    <div className="flex flex-col gap-4">
      <p aria-live="polite" className="text-sm text-ink-2">
        {run.data.agent_version} on {run.data.eval_set} · {progress.scored} of {progress.cases} cases scored
      </p>
      {summary && (
        <>
          <MetricBars metrics={summary.metrics} minimums={minimums} />
          <p className="flex flex-wrap gap-4 text-xs text-muted">
            <span>Pass rate {formatPercent(summary.pass_rate)}</span>
            <span>Failed runs {summary.failures}</span>
            <span>Tokens / case {Math.round(summary.tokens)}</span>
            <span>Tool calls / case {summary.tool_calls.toFixed(1)}</span>
            <span>Duration / case {formatMs(summary.duration_ms)}</span>
          </p>
        </>
      )}
      <ResultsTable results={run.data.results ?? []} />
    </div>
  );
}
