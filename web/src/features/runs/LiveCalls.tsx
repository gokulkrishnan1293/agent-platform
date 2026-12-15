import type { LiveCall } from './liveDeltas';

type Props = { calls: LiveCall[]; runId: string };

/** Model calls still streaming, replaced by their model_call event when it arrives (docs/10-ui.md). */
export function LiveCalls({ calls, runId }: Props) {
  if (!calls.length) return null;
  return (
    <section aria-label="Streaming model calls" aria-live="polite" className="space-y-3">
      {calls.map((call) => (
        <article
          key={call.key}
          className="space-y-2 rounded-2xl border border-event-model bg-surface p-4 text-sm"
        >
          <p className="flex items-center gap-2 text-xs text-muted">
            <span className="size-2 animate-pulse rounded-full bg-accent motion-reduce:animate-none" />
            <span className="font-medium text-accent-ink">Streaming</span>
            <span className="font-mono">
              {call.step_id}
              {call.item_index != null && ' · item ' + (call.item_index + 1)} · turn {call.turn}
              {call.run_id !== runId && ' · child run'}
            </span>
          </p>
          {!call.parts.length && <p className="text-muted">Thinking…</p>}
          {call.parts.map((part, i) =>
            part.type === 'reasoning' ? (
              <div key={i}>
                <h4 className="text-xs font-medium text-muted">Reasoning</h4>
                <p className="break-words whitespace-pre-wrap text-muted italic">{part.text}</p>
              </div>
            ) : part.type === 'text' ? (
              <p key={i} className="break-words whitespace-pre-wrap">
                {part.text}
              </p>
            ) : (
              <div key={i}>
                <h4 className="font-mono text-xs text-muted">{part.tool ?? 'tool call'}</h4>
                <pre className="overflow-x-auto rounded-lg bg-soft p-2 font-mono text-xs break-all whitespace-pre-wrap">
                  {part.text}
                </pre>
              </div>
            ),
          )}
        </article>
      ))}
    </section>
  );
}
