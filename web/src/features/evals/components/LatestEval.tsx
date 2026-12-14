import { useEvalRun, useGate } from '../hooks/useEvals';
import { GateStatus } from './GateStatus';
import { MetricBars } from './MetricBars';

/** The agent drawer's Evals tab: the draft's gate check and its gating eval run's metrics against the gate. */
export function LatestEval({ agent }: { agent: string }) {
  const gate = useGate(agent);
  const run = useEvalRun(gate.data?.eval_run_id);
  if (!gate.data) return <p className="text-sm text-muted">{gate.error?.message ?? 'Loading…'}</p>;
  const minimums = Object.fromEntries(gate.data.rows.map((r) => [r.metric, r.minimum]));
  return (
    <div className="flex flex-col gap-4">
      <GateStatus gate={gate.data} />
      {run.data?.summary ? (
        <MetricBars metrics={run.data.summary.metrics} minimums={minimums} />
      ) : (
        <p className="text-sm text-muted">
          Run evals on the draft from the builder's Evals tab to see its metrics.
        </p>
      )}
    </div>
  );
}
