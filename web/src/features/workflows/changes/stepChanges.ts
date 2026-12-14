import type { ApplicationDefinition, WorkflowStep } from '../../../lib/contracts';
import { waitsFor } from '../order';

export type StepChange = { step: string | null; kind: 'added' | 'removed' | 'changed'; message: string };

const same = (a: unknown, b: unknown) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
const runs = (s: WorkflowStep) =>
  s.type === 'agent' ? `${s.agent.name}@${s.agent.version}` : `${s.tool.name}@${s.tool.version}`;

/** What one step changed, in words: what it runs, memory, inputs, waits, for_each, feedback. */
function describe(draft: WorkflowStep, live: WorkflowStep, waits: [string[], string[]]): string[] {
  const out: string[] = [];
  if (runs(draft) !== runs(live)) out.push(`${runs(live)} → ${runs(draft)}`);
  if (draft.type === 'agent' && live.type === 'agent') {
    if ((draft.memory_mode ?? 'on') !== (live.memory_mode ?? 'on'))
      out.push(`memory ${live.memory_mode ?? 'on'} → ${draft.memory_mode ?? 'on'}`);
    if (!same(draft.feedback_policy, live.feedback_policy)) out.push('feedback policy');
  }
  if (!same(draft.inputs, live.inputs)) out.push('inputs');
  if (!same([...waits[0]].sort(), [...waits[1]].sort()))
    out.push(`waits for ${waits[0].join(', ') || 'the run'}`);
  if (!same(draft.for_each, live.for_each)) out.push(`for_each ${draft.for_each ?? 'removed'}`);
  if (!same(draft.description, live.description)) out.push('description');
  return out;
}

/** The draft against the live version, per step (and the output mapping), for the canvas marks and the bar. */
export function stepChanges(draft: ApplicationDefinition, live: ApplicationDefinition): StepChange[] {
  const draftWaits = waitsFor(draft.steps);
  const liveWaits = waitsFor(live.steps);
  const changes: StepChange[] = [];
  for (const step of draft.steps) {
    const before = live.steps.find((s) => s.id === step.id);
    if (!before) {
      changes.push({ step: step.id, kind: 'added', message: `added: runs ${runs(step)}` });
      continue;
    }
    const what = describe(step, before, [draftWaits[step.id] ?? [], liveWaits[step.id] ?? []]);
    if (what.length) changes.push({ step: step.id, kind: 'changed', message: what.join(' · ') });
  }
  for (const step of live.steps)
    if (!draft.steps.some((s) => s.id === step.id))
      changes.push({ step: null, kind: 'removed', message: `step ${step.id} removed (ran ${runs(step)})` });
  if (!same(draft.output, live.output))
    changes.push({ step: null, kind: 'changed', message: 'output mapping' });
  if (!same(draft.input_schema, live.input_schema) || !same(draft.output_schema, live.output_schema))
    changes.push({ step: null, kind: 'changed', message: 'contract' });
  return changes;
}
