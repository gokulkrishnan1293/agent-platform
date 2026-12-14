import { Pill } from '../../../ui';
import { formatScore } from '../score';
import type { GateCheck } from '../types';

/** The gate check as a banner and one row per metric: value, minimum, published baseline. */
export function GateStatus({ gate }: { gate: GateCheck }) {
  const tone = gate.passed ? 'good' : gate.configured ? 'bad' : 'warn';
  const label = gate.passed ? 'Gate met' : gate.configured ? 'Gate not met' : 'No gate';
  return (
    <div className="flex flex-col gap-2 rounded-lg bg-soft p-3 text-sm">
      <p className="flex flex-wrap items-center gap-2">
        <Pill tone={tone}>{label}</Pill>
        {gate.eval_set && <span className="font-mono text-xs text-muted">{gate.eval_set}</span>}
        <span className="text-xs text-ink-2">{gate.reason}</span>
      </p>
      {gate.rows.length > 0 && (
        <table className="text-xs">
          <thead className="text-left text-muted">
            <tr>
              <th className="font-medium">Metric</th>
              <th className="font-medium">Draft</th>
              <th className="font-medium">Minimum</th>
              <th className="font-medium">
                Published{gate.baseline_version ? ` ${gate.baseline_version}` : ''}
              </th>
            </tr>
          </thead>
          <tbody className="font-mono">
            {gate.rows.map((row) => (
              <tr key={row.metric} className={row.passed ? '' : 'text-danger'}>
                <td>{row.metric}</td>
                <td>{formatScore(row.value)}</td>
                <td>{formatScore(row.minimum)}</td>
                <td>{formatScore(row.baseline)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
