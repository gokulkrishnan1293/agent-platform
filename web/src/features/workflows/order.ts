import type { WorkflowStep } from '../../lib/contracts';

/** What each step waits for: its `after`, or the previous step when `after` is omitted (docs/09). */
export function waitsFor(steps: WorkflowStep[]): Record<string, string[]> {
  return Object.fromEntries(
    steps.map((step, i) => {
      const previous = i > 0 ? [steps[i - 1]?.id ?? ''] : [];
      return [step.id, step.after ?? previous];
    }),
  );
}

/** Steps no other step waits for: their outputs reach the workflow's output. */
export function lastSteps(steps: WorkflowStep[]): string[] {
  const waits = waitsFor(steps);
  const awaited = new Set(Object.values(waits).flat());
  return steps.map((s) => s.id).filter((id) => !awaited.has(id));
}

/** Steps a step may wait for: the ones before it, so the order stays acyclic. */
export const earlier = (steps: WorkflowStep[], id: string) =>
  steps
    .slice(
      0,
      Math.max(
        0,
        steps.findIndex((s) => s.id === id),
      ),
    )
    .map((s) => s.id);
