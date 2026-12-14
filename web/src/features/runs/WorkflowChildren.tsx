import { Link } from 'react-router-dom';

import { duration, runPath, type Run, type TraceEvent } from './api';
import { RunStatus } from './RunStatus';

type StepRow = { id: string; status: string; ms?: number; started: number };

/** The workflow's steps in the order they started (parallel ones overlap), each with its child runs. */
export function WorkflowChildren({ run, events }: { run: Run; events: TraceEvent[] }) {
  const steps = new Map<string, StepRow>();
  for (const event of events) {
    if (!event.step_id || event.item_index != null) continue;
    if (event.kind === 'step_started' && !steps.has(event.step_id)) {
      steps.set(event.step_id, { id: event.step_id, status: 'running', started: event.seq });
    } else if (event.kind === 'step_finished') {
      const row = steps.get(event.step_id);
      if (row) Object.assign(row, { status: event.data.status ?? 'succeeded', ms: event.duration_ms });
    }
  }
  const children = run.children ?? [];
  for (const child of children) {
    if (!steps.has(child.step_id))
      steps.set(child.step_id, { id: child.step_id, status: 'running', started: Infinity });
  }
  const rows = [...steps.values()].sort((a, b) => a.started - b.started);
  if (!rows.length) return null;
  return (
    <section aria-label="Workflow steps" className="rounded-2xl border border-line bg-surface p-4">
      <h2 className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">Workflow steps</h2>
      <ul className="flex flex-col divide-y divide-line">
        {rows.map((row) => (
          <li key={row.id} className="flex flex-wrap items-center gap-3 py-2">
            <span className="font-mono text-sm">{row.id}</span>
            <RunStatus status={row.status} />
            <span className="text-xs text-muted">{duration(row.ms)}</span>
            <span className="ml-auto flex flex-wrap gap-2">
              {children
                .filter((c) => c.step_id === row.id)
                .map((c) => (
                  <Link
                    key={c.run_id}
                    to={runPath(c.run_id)}
                    className="rounded-full bg-link-soft px-2 py-0.5 font-mono text-xs text-link-ink hover:underline"
                  >
                    {c.agent}
                    {c.item_index !== null ? ` [${c.item_index}]` : ''} · {c.status}
                  </Link>
                ))}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
