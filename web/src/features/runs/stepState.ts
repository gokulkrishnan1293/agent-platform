import type { TraceEvent } from './api';

export function stepState(events: TraceEvent[], status?: string) {
  const active = new Set<number | undefined>();
  let failed = false;
  let finished = 0;
  for (const e of events) {
    if (e.kind === 'step_started') active.add(e.item_index);
    if (e.kind === 'step_finished') {
      active.delete(e.item_index);
      finished++;
    }
    if (e.kind === 'error' || e.data.status === 'failed') failed = true;
  }
  if (failed) return 'Error';
  if (active.size) return status === 'running' ? 'Running' : 'Stopped';
  return finished ? 'Complete' : 'Recorded';
}
