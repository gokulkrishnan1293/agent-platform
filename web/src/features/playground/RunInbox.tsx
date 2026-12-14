import { useState } from 'react';
import { formatTime } from '../../lib/format';
import { RunCard, RunStatus, type Run } from '../runs';

export function RunInbox({ runs }: { runs: Run[] }) {
  const [selected, select] = useState<string>();
  const current = runs.find((r) => r.id === selected) ?? runs[0];
  if (!current) return null;
  return (
    <div className="grid min-w-0 items-start gap-4 md:grid-cols-[12.5rem_minmax(0,1fr)]">
      <aside className="min-w-0 rounded-2xl border border-line bg-surface p-2 shadow-sm">
        <h3 className="px-3 py-2 text-sm font-semibold">Session runs · {runs.length}</h3>
        <div className="flex max-h-[60vh] gap-1 overflow-auto md:flex-col">
          {runs.map((run) => (
            <button
              key={run.id}
              aria-pressed={current.id === run.id}
              onClick={() => select(run.id)}
              className="flex shrink-0 flex-col items-start gap-1.5 rounded-xl border border-transparent px-3 py-3 text-left hover:bg-soft aria-pressed:border-accent/30 aria-pressed:bg-accent-soft"
            >
              <RunStatus status={run.status} />
              <span className="text-xs text-ink-2">{formatTime(run.queued_at)}</span>
              <span className="font-mono text-xs text-muted">
                {run.agent_version} · {run.id.slice(-6)}
              </span>
            </button>
          ))}
        </div>
      </aside>
      <RunCard key={current.id} id={current.id} />
    </div>
  );
}
