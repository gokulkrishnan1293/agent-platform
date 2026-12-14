import { Link } from 'react-router-dom';
import { formatMs, formatTime } from '../../../lib/format';
import { StatusDot } from '../../../ui';
import type { RecentCall } from '../api';

export function RecentCalls({ calls }: { calls: RecentCall[] }) {
  if (calls.length === 0) return <p className="text-sm text-muted">No calls yet.</p>;
  return (
    <ul className="divide-y divide-line-2 rounded-lg border border-line-2 text-xs">
      {calls.map((call) => (
        <li key={call.run_id + call.ts} className="flex items-center gap-3 px-3 py-2">
          <StatusDot tone={call.status === 'ok' ? 'good' : 'bad'} />
          <span className="sr-only">{call.status}</span>
          <span className="font-mono text-ink-2">{formatTime(call.ts)}</span>
          <span className="font-mono">@{call.version}</span>
          <span className="text-muted">{call.mode}</span>
          <span className="font-mono">{formatMs(call.duration_ms)}</span>
          {call.error && <span className="truncate text-danger">{call.error}</span>}
          <Link className="ml-auto font-mono text-link hover:underline" to={'/runs/' + call.run_id}>
            {call.run_id}
          </Link>
        </li>
      ))}
    </ul>
  );
}
