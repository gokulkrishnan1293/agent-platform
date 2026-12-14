import type { Run, TraceEvent } from '../api';
import { EventDetail } from '../EventDetail';
import { WorkflowChildren } from '../WorkflowChildren';

type Props = { run: Run; events: TraceEvent[]; selected: number; select: (n: number) => void };

/** The detail panel beside the canvas: the selected event, or for a workflow run its steps and child runs. */
export function SidePanel({ run, events, selected, select }: Props) {
  const current = events[selected - 1];
  if (current) {
    return (
      <EventDetail
        key={current.id}
        event={current}
        start={events[0]?.ts ?? run.queued_at}
        close={() => select(0)}
        cited={new Set((run.items ?? []).flatMap((item) => item.memory_used ?? []))}
      />
    );
  }
  if (run.children) return <WorkflowChildren run={run} events={events} />;
  return (
    <p className="rounded-2xl border border-dashed border-line p-5 text-sm text-muted">
      Select a node to see its event: decision summary, tool arguments and result, memories and context.
    </p>
  );
}
