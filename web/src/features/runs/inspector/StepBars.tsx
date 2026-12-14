import { duration, type View } from '../api';

/** A compact timeline under the canvas: one bar per step across the run's time; a click selects its first event. */
export function StepBars({ events, select }: Pick<View, 'events' | 'select'>) {
  const at = (ts: string) => Date.parse(ts);
  const start = at(events[0]?.ts ?? '');
  const end = Math.max(...events.map((e) => at(e.ts) + (e.duration_ms ?? 0)));
  const total = Math.max(1, end - start);
  const steps = new Map<string, { first: number; from: number; to: number }>();
  for (const e of events) {
    if (!e.step_id) continue;
    const from = at(e.ts) - start;
    const to = from + (e.duration_ms ?? 0);
    const step = steps.get(e.step_id);
    if (!step) steps.set(e.step_id, { first: e.seq, from, to });
    else step.to = Math.max(step.to, to);
  }
  if (!steps.size) return null;
  return (
    <ol
      aria-label="Steps over time"
      className="flex max-h-36 flex-col gap-1 overflow-y-auto border-t border-line bg-surface px-4 py-2"
    >
      {[...steps].map(([id, step]) => (
        <li key={id} className="grid grid-cols-[9rem_minmax(0,1fr)_4rem] items-center gap-3 text-xs">
          <span className="truncate font-mono">{id}</span>
          <span className="relative h-3 rounded bg-soft">
            <button
              type="button"
              aria-label={`Select step ${id}`}
              onClick={() => select(step.first)}
              className="absolute inset-y-0 min-w-1.5 rounded bg-event-model/70 hover:bg-event-model"
              style={{
                left: `${(step.from / total) * 100}%`,
                width: `${((step.to - step.from) / total) * 100}%`,
              }}
            />
          </span>
          <span className="text-right text-muted tabular-nums">{duration(step.to - step.from)}</span>
        </li>
      ))}
    </ol>
  );
}
