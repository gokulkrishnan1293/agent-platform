import { formatMs } from '../../../lib/format';
import { useComparison } from '../hooks/useEvals';
import { formatScore, signed } from '../score';

/** Two eval runs on the same set side by side: metric deltas, cases that flipped, usage deltas. */
export function CompareView({ a, b }: { a: string; b: string }) {
  const compared = useComparison(a, b);
  if (!compared.data) return <p className="text-sm text-muted">{compared.error?.message ?? 'Comparing…'}</p>;
  const { metrics, cases } = compared.data;
  const left = compared.data.a.summary?.metrics ?? {};
  const right = compared.data.b.summary?.metrics ?? {};
  const flipped = cases.filter((c) => c.flipped);
  return (
    <div className="flex flex-col gap-4 text-sm">
      <table className="w-full text-xs">
        <thead className="text-left text-muted">
          <tr>
            <th className="font-medium">Metric</th>
            <th className="font-medium">A · {compared.data.a.agent_version}</th>
            <th className="font-medium">B · {compared.data.b.agent_version}</th>
            <th className="font-medium">Change</th>
          </tr>
        </thead>
        <tbody className="font-mono">
          {metrics.map((m) => {
            const delta = (right[m] ?? 0) - (left[m] ?? 0);
            return (
              <tr key={m}>
                <td>{m}</td>
                <td>{formatScore(left[m])}</td>
                <td>{formatScore(right[m])}</td>
                <td className={delta < 0 ? 'text-danger' : delta > 0 ? 'text-accent-ink' : ''}>
                  {signed(delta)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <h4 className="font-medium">
        {flipped.length} case{flipped.length === 1 ? '' : 's'} flipped · {cases.length} compared
      </h4>
      <ul className="flex flex-col gap-1 text-xs">
        {cases.map((c) => (
          <li key={c.case_id} className="grid grid-cols-[6rem_5rem_4rem_1fr] gap-2 font-mono">
            <span>{c.case_id.slice(-8)}</span>
            <span
              className={c.flipped === 'broke' ? 'text-danger' : c.flipped ? 'text-accent-ink' : 'text-muted'}
            >
              {c.flipped ?? 'same'}
            </span>
            <span>{signed(c.delta)}</span>
            <span className="text-muted">
              tokens {signed(c.usage_delta.tokens, 0)} · {formatMs(c.usage_delta.duration_ms)}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
