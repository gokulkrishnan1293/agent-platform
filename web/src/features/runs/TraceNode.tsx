import { Cpu, Wrench } from 'lucide-react';
import { StatusDot } from '../../ui';
import { title, type TraceEvent } from './api';
import { EventIcon } from './EventIcon';

type Props = { event: TraceEvent; selected: boolean; state?: string; count: number };
export function TraceNode({ event, selected, state, count }: Props) {
  const agent = event.data.type === 'agent';
  const Icon = agent ? Cpu : Wrench;
  const live = state === 'Running';
  const border = state === 'Error' ? 'border-danger' : live ? 'border-accent' : 'border-line';
  return (
    <div
      className={`rounded-2xl border bg-surface p-3.5 text-left text-ink shadow-sm ${border} ${selected || live ? 'ring-4 ring-accent/20' : ''}`}
    >
      {state ? (
        <>
          <div
            className={`flex items-center gap-2 text-xs font-medium ${agent ? 'text-accent' : 'text-muted'}`}
          >
            <Icon aria-hidden size={16} />
            {event.data.type ?? 'runtime'} step
          </div>
          <span className="my-2 block truncate text-base font-semibold">{event.step_id}</span>
          <div className="flex items-center gap-2 text-xs text-muted">
            <StatusDot
              tone={state === 'Error' ? 'bad' : state === 'Stopped' ? 'neutral' : 'good'}
              live={live}
            />
            {state} · {count} {count === 1 ? 'event' : 'events'}
          </div>
        </>
      ) : (
        <div className="flex items-center gap-3">
          <EventIcon event={event} />
          <div className="min-w-0">
            <span className="block truncate text-sm font-semibold">{title(event)}</span>
            <span className="text-xs text-muted">
              #{event.seq} · {event.kind.replaceAll('_', ' ')}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
