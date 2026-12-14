import { useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { CodeBlock } from '../../ui';
import { duration, title, type TraceEvent } from './api';
import { EventIcon } from './EventIcon';

export function EventData({ event }: { event: TraceEvent }) {
  const [open, setOpen] = useState(false);
  return (
    <details className="group relative" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary className="flex list-none items-center gap-3 rounded-xl py-1.5 hover:bg-card [&::-webkit-details-marker]:hidden">
        <EventIcon event={event} />
        <span className="min-w-0 flex-1">
          <span className="block truncate text-sm font-medium">{title(event)}</span>
          <span className="block truncate font-mono text-xs text-muted">
            #{event.seq} {event.step_id} {event.item_index != null && '· item ' + (event.item_index + 1)}
          </span>
        </span>
        <span className="text-xs text-muted">{duration(event.duration_ms)}</span>
        <ChevronDown aria-hidden size={16} className="text-muted group-open:rotate-180" />
      </summary>
      {open && (
        <div className="my-2 ml-11 space-y-2 text-sm">
          {event.data.decision_summary && <p className="break-words">{event.data.decision_summary}</p>}
          {event.blob != null && <p className="text-xs text-muted">Open the run for the full payload.</p>}
          <CodeBlock value={event.data} />
        </div>
      )}
    </details>
  );
}
