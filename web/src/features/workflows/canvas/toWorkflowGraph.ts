import type { Edge } from '@xyflow/react';

import type { ApplicationDefinition } from '../../../lib/contracts';
import type { Problem } from '../../agents';
import type { CanvasNode } from '../../builder/canvas/toGraph';
import type { StepNodeData } from '../../builder/nodes/nodeData';
import { lastSteps, waitsFor } from '../order';

export const INPUT = 'workflow:input';
export const OUTPUT = 'workflow:output';
const nodeId = (stepId: string) => `step:${stepId}`;
export const stepOf = (id: string) => (id.startsWith('step:') ? id.slice(5) : null);

/** Run input, one node per step and the output; edges are what each step waits for. */
export function toWorkflowGraph(
  definition: ApplicationDefinition,
  problems: Problem[],
  selected: string | null,
  changes: Record<string, string> = {},
) {
  const steps: CanvasNode[] = definition.steps.map((step) => {
    const mine = problems.filter((p) => p.step === step.id);
    const data: StepNodeData = {
      kind: step.type,
      stepId: step.id,
      subtitle:
        step.type === 'tool'
          ? `${step.tool.name}@${step.tool.version}`
          : `${step.agent.name}@${step.agent.version}`,
      chips: step.type === 'agent' ? [`memory ${step.memory_mode ?? 'on'}`] : [],
      forEach: step.for_each,
      errors: mine
        .filter((p) => p.severity === 'error')
        .map((p) => (p.field ? `${p.field}: ${p.message}` : p.message)),
      warnings: mine.filter((p) => p.severity === 'warning').length,
      selected: selected === step.id,
      changed: changes[step.id],
    };
    return { id: nodeId(step.id), type: 'step', position: { x: 0, y: 0 }, data };
  });
  const locked = (id: string, label: string): CanvasNode => ({
    id,
    type: 'locked',
    position: { x: 0, y: 0 },
    data: { stepId: label, note: '', selected: false },
  });
  const edge = (source: string, target: string, deletable: boolean): Edge => ({
    id: `${source}->${target}`,
    source,
    target,
    deletable,
    style: { stroke: 'var(--color-event-input)', strokeWidth: 2 },
  });
  const waits = waitsFor(definition.steps);
  const edges = definition.steps.flatMap((step) => {
    const sources = waits[step.id] ?? [];
    if (!sources.length) return [edge(INPUT, nodeId(step.id), false)];
    return sources.map((s) => edge(nodeId(s), nodeId(step.id), true));
  });
  edges.push(...lastSteps(definition.steps).map((id) => edge(nodeId(id), OUTPUT, false)));
  return { nodes: [locked(INPUT, 'run input'), ...steps, locked(OUTPUT, 'output')], edges };
}
