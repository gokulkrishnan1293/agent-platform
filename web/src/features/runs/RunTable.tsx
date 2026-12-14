import { AgentMark } from '../../ui';
import { Link } from 'react-router-dom';
import { duration, type Run } from './api';
import { RunStatus } from './RunStatus';
export function RunTable({ rows }: { rows: Run[] }) {
  return (
    <div className="overflow-x-auto rounded-2xl border border-line bg-surface shadow-sm">
      <table className="w-full text-left text-sm whitespace-nowrap">
        <thead className="bg-soft text-xs text-muted">
          <tr>
            {['What ran', 'Status', 'Mode', 'Duration', 'Tokens', 'Queued'].map((label) => (
              <th className="px-4 py-3 font-medium" key={label}>
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((run) => (
            <tr key={run.id} className="border-t border-line-2 hover:bg-soft">
              <td className="px-4 py-3">
                <Link
                  className="flex items-center gap-3 font-medium text-accent-ink hover:underline"
                  to={'/runs/' + run.id}
                >
                  {run.agent && <AgentMark name={run.agent} small />}
                  <span>
                    {run.agent ?? run.tool?.name ?? `workflow ${run.case_key ?? ''}`} ·{' '}
                    {run.agent_version ?? run.tool?.version ?? run.application_version}
                    <span className="block font-mono text-xs text-muted">{run.id.slice(-8)}</span>
                  </span>
                </Link>
              </td>
              <td className="px-4">
                <RunStatus status={run.status} />
              </td>
              <td className="px-4">
                {run.mode}
                {run.mode === 'application' && run.case_key && (
                  <span className="block font-mono text-xs text-muted">{run.case_key}</span>
                )}
              </td>
              <td className="px-4">{duration(run.usage?.duration_ms)}</td>
              <td className="px-4">
                {run.usage
                  ? ((run.usage.tokens_in ?? 0) + (run.usage.tokens_out ?? 0)).toLocaleString()
                  : '—'}
              </td>
              <td className="px-4 text-xs text-muted">{new Date(run.queued_at).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
