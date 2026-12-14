import {
  CircleCheck,
  CirclePlay,
  Cpu,
  Database,
  FileText,
  ListChecks,
  TriangleAlert,
  Workflow,
  Wrench,
} from 'lucide-react';
import type { TraceEvent } from './api';

const kinds: Record<string, [typeof Cpu, string]> = {
  tool_call: [Wrench, 'bg-link-soft text-link'],
  model_call: [Cpu, 'bg-accent-soft text-accent'],
  validation: [ListChecks, 'bg-warn-soft text-warn-ink'],
  error: [TriangleAlert, 'bg-danger-soft text-danger'],
  run_started: [CirclePlay, 'bg-soft text-muted'],
  run_finished: [CircleCheck, 'bg-soft text-ink'],
  step_started: [Workflow, 'bg-soft text-muted'],
  step_finished: [CircleCheck, 'bg-soft text-ink'],
  memory_read: [Database, 'bg-memory-soft text-memory'],
  memory_write: [Database, 'bg-memory-soft text-memory'],
};
export function EventIcon({ event }: { event: TraceEvent }) {
  const failed = event.data.status === 'failed' || event.data.status === 'error';
  const step = event.kind === 'step_started' && event.data.type;
  const kind = step === 'agent' ? 'model_call' : step === 'tool' ? 'tool_call' : event.kind;
  const [Icon, tone] = kinds[failed ? 'error' : kind] ?? [FileText, 'bg-soft text-muted'];
  return (
    <span aria-hidden className={`grid size-8 shrink-0 place-items-center rounded-[10px] ${tone}`}>
      <Icon size={16} />
    </span>
  );
}
