import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Button, CodeBlock } from '../../ui';
import { duration, payload, title, type TraceEvent } from './api';
import { MemoryLoaded } from './MemoryLoaded';
import { MemoryWritten } from './MemoryWritten';
import { ReasoningDetail } from './ReasoningDetail';

export function EventDetail({
  event,
  start,
  close,
  cited = new Set(),
}: {
  event: TraceEvent;
  start: string;
  close: () => void;
  cited?: Set<string>;
}) {
  const full = useQuery({
    queryKey: ['payload', event.id],
    queryFn: () => payload(event),
    enabled: !!event.blob,
  });
  const data = full.data ?? event.data;
  const total = Object.values(data.context ?? {}).reduce((a, b) => a + b, 0);
  const [copied, set] = useState(false);
  return (
    <aside
      aria-label="Event details"
      className="min-w-0 space-y-4 rounded-2xl border border-line bg-surface p-5 shadow-sm"
    >
      <div className="flex items-center justify-between text-xs text-muted">
        <span>
          #{event.seq} · +{duration(Date.parse(event.ts) - Date.parse(start))}
        </span>
        <Button aria-label="Close event details" onClick={close}>
          ×
        </Button>
      </div>
      <h3 className="font-semibold break-words">{title(event)}</h3>
      <p className="font-mono text-xs text-muted">
        {event.kind} · {event.step_id ?? 'run'}{' '}
        {event.item_index !== undefined && ' · item ' + (event.item_index + 1)}
      </p>
      {data.decision_summary && (
        <section>
          <h4 className="text-xs font-medium text-muted">Decision summary</h4>
          <p className="mt-1 text-sm break-words">{data.decision_summary}</p>
        </section>
      )}
      <ReasoningDetail data={data} loading={full.isLoading} />
      {data.context && (
        <section className="space-y-2 text-xs">
          <h4 className="font-semibold">Context · estimated tokens</h4>
          {Object.entries(data.context).map(([key, value]) => (
            <div className="grid grid-cols-[5rem_1fr_3rem] items-center gap-2" key={key}>
              <span>{key.replace('_', ' ')}</span>
              <div className="h-2 overflow-hidden rounded-full bg-chip">
                <div
                  className="h-full rounded-full bg-accent"
                  style={{ width: (100 * value) / (total || 1) + '%' }}
                />
              </div>
              <span className="text-right font-mono">{value}</span>
            </div>
          ))}
          <p>
            {data.tokens_in} in · {data.tokens_out} out
          </p>
          {data.skill && (
            <p>
              Skill · {data.skill.name} v{data.skill.version}
            </p>
          )}
        </section>
      )}
      {event.kind === 'memory_read' && <MemoryLoaded data={data} cited={cited} />}
      {event.kind === 'memory_write' && data.source === 'remember' && <MemoryWritten data={data} />}
      {full.error && <p role="alert">{full.error.message}</p>}
      <CodeBlock value={data} />
      <Button
        onClick={() =>
          void navigator.clipboard.writeText(JSON.stringify(event, null, 2)).then(() => set(true))
        }
      >
        {copied ? 'Copied' : 'Copy raw event'}
      </Button>
    </aside>
  );
}
