import { History } from 'lucide-react';
import { Link } from 'react-router-dom';
import type { AgentSummary } from '../types';

export function Activity({ agents }: { agents: AgentSummary[] }) {
  const published = agents.filter((a) => a.latest_version).length;
  const runs = agents.reduce((n, a) => n + (a.activity?.runs ?? 0), 0);
  return (
    <section
      aria-label="Workspace activity"
      className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-muted"
    >
      <h2 className="text-lg font-semibold tracking-tight text-ink">Agent library</h2>
      <span>
        {agents.length} total · {published} published · {runs.toLocaleString()} {runs === 1 ? 'run' : 'runs'}{' '}
        in 30 days
      </span>
      <Link
        className="ml-auto inline-flex items-center gap-2 font-medium text-accent-ink hover:underline"
        to="/runs"
      >
        <History aria-hidden size={16} /> Run history
      </Link>
    </section>
  );
}
