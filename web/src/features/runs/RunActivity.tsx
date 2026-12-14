import { ChevronDown } from 'lucide-react';
import { useState } from 'react';
import { type TraceEvent } from './api';
import { EventData } from './EventData';
import { EventIcon } from './EventIcon';
import { stepState } from './stepState';

function StepActivity({
  first,
  events,
  status,
}: {
  first: TraceEvent;
  events: TraceEvent[];
  status: string;
}) {
  const [open, setOpen] = useState(false);
  const calls = Array.from(new Set(events.flatMap((e) => (e.data.tool ? [e.data.tool] : []))));
  const state = stepState(events, status);
  return (
    <details className="group/step relative" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary className="flex list-none items-center gap-3 rounded-xl py-2 hover:bg-card [&::-webkit-details-marker]:hidden">
        <EventIcon event={first} />
        <span className="min-w-0 flex-1">
          <span className="block truncate text-sm font-medium">{first.step_id}</span>
          <span className="block truncate text-xs text-muted">
            {events.length} {events.length === 1 ? 'event' : 'events'}{' '}
            {calls.length > 0 && '· ' + calls.join(', ')}
          </span>
        </span>
        <span
          className={`text-xs font-medium ${state === 'Error' ? 'text-danger' : state === 'Running' ? 'text-accent' : 'text-muted'}`}
        >
          {state}
        </span>
        <ChevronDown aria-hidden size={16} className="text-muted group-open/step:rotate-180" />
      </summary>
      {open && (
        <div className="my-2 max-h-80 overflow-auto rounded-xl border border-line-2 bg-card px-3 sm:ml-11">
          {events.map((e) => (
            <EventData key={e.id} event={e} />
          ))}
        </div>
      )}
    </details>
  );
}

export function RunActivity({ events, status }: { events: TraceEvent[]; status: string }) {
  const groups: TraceEvent[][] = [];
  for (const e of events) {
    const prev = groups.at(-1);
    if (e.step_id && prev?.[0]?.step_id === e.step_id) prev.push(e);
    else groups.push([e]);
  }
  return (
    <ol aria-label="Run activity" className="max-h-[32rem] overflow-auto">
      {groups.map((group) => {
        const first = group[0];
        if (!first) return null;
        return (
          <li
            key={first.id}
            className="relative py-1 before:absolute before:top-6 before:bottom-[-1.5rem] before:left-4 before:border-l before:border-line last:before:hidden"
          >
            {first.step_id ? (
              <StepActivity first={first} events={group} status={status} />
            ) : (
              <EventData event={first} />
            )}
          </li>
        );
      })}
    </ol>
  );
}
