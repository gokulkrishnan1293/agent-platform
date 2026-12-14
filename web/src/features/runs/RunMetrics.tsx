import { duration, type Run, type TraceEvent } from './api';

/** The run's totals as a row of small boxes under the inspector's title. */
export function RunMetrics({ run, events }: { run: Run; events: TraceEvent[] }) {
  const usage = run.usage;
  const tokens = (usage?.tokens_in ?? 0) + (usage?.tokens_out ?? 0);
  const metrics = [
    ['Duration', duration(usage?.duration_ms)],
    ['Steps', new Set(events.map((e) => e.step_id).filter(Boolean)).size],
    ['Tokens', tokens.toLocaleString()],
    ['Cost', usage?.cost_usd != null ? '$' + usage.cost_usd.toFixed(4) : '—'],
    ['Tool calls', usage?.tool_calls ?? 0],
    ['Memory reads', events.filter((e) => e.kind === 'memory_read').length],
    ['Memory writes', events.filter((e) => e.kind === 'memory_write').length],
    ['Items', run.items?.length ?? 0],
  ] as const;
  return (
    <dl className="grid grid-cols-4 gap-2 pb-1 sm:grid-cols-8">
      {metrics.map(([label, value]) => (
        <div key={label} className="min-w-0 rounded-lg border border-line-2 bg-card px-3 py-2">
          <dt className="truncate text-[11px] text-muted">{label}</dt>
          <dd className="mt-0.5 truncate font-serif text-lg leading-tight tabular-nums">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
