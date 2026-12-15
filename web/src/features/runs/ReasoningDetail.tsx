import { useState } from 'react';
import { Button } from '../../ui';
import type { Data } from './api';

type Props = { data: Data; loading: boolean };

/** A model call's reasoning: tokens, summary and, on demand, the full text from the event payload. */
export function ReasoningDetail({ data, loading }: Props) {
  const [open, setOpen] = useState(false);
  if (data.reasoning_tokens === undefined && !data.reasoning_redacted) return null;
  const full = data.reasoning ?? data.reasoning_summary;
  return (
    <section className="space-y-1 text-sm">
      <h4 className="text-xs font-medium text-muted">Reasoning · {data.reasoning_tokens ?? 0} tokens</h4>
      {data.reasoning_summary ? (
        <p className="break-words whitespace-pre-wrap text-muted italic">
          {open && full ? full : data.reasoning_summary}
        </p>
      ) : (
        <p className="text-xs text-muted">The provider returned no reasoning text, only its token count.</p>
      )}
      {data.reasoning_redacted && (
        <p className="text-xs text-muted">The provider withheld some of the reasoning.</p>
      )}
      {data.reasoning_summary && (
        <Button disabled={loading} onClick={() => setOpen((o) => !o)}>
          {loading ? 'Loading…' : open ? 'Show summary' : 'Show full reasoning'}
        </Button>
      )}
    </section>
  );
}
