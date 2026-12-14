import { duration, type Run, type TraceEvent } from './api';

export function RunMetrics({ run, events }: { run: Run; events: TraceEvent[] }) {
  const usage = run.usage;
  const tokens = (usage?.tokens_in ?? 0) + (usage?.tokens_out ?? 0);
  const metrics = [
    ['Duration', duration(usage?.duration_ms)],
    ['Steps', new Set(events.map((e) => e.step_id).filter(Boolean)).size],
    ['Tokens', tokens.toLocaleString()],
    ['Tool calls', usage?.tool_calls ?? 0],
    ['Memory reads', events.filter((e) => e.kind === 'memory_read').length],
    ['Memory writes', events.filter((e) => e.kind === 'memory_write').length],
    ['Items', run.items?.length ?? 0],
    ['Cost', usage?.cost_usd != null ? '$' + usage.cost_usd.toFixed(4) : '—'],
  ] as const;
  return (
    <dl className="grid grid-cols-2 gap-y-4 rounded-2xl border border-line bg-surface py-4 shadow-sm sm:grid-cols-4 xl:grid-cols-8">
      {metrics.map(([label, value]) => (
        <div key={label} className="px-5 xl:border-l xl:border-line-2 xl:first:border-none">
          <dt className="text-xs text-muted">{label}</dt>
          <dd className="mt-1 font-serif text-2xl leading-none tabular-nums">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
