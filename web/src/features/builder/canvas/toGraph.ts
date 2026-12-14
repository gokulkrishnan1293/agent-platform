import type { Edge, Node } from '@xyflow/react';

import type { AgentDefinition } from '../../../lib/contracts';
import type { Problem } from '../../agents';
import { LOCKED_STEPS, type LockedNodeData, type StepNodeData } from '../nodes/nodeData';

export type CanvasNode = Node<StepNodeData, 'step'> | Node<LockedNodeData, 'locked'>;

/** Nodes for the locked steps and the agent's steps in a line, each step marked with its problems. */
export function toGraph(definition: AgentDefinition, problems: Problem[], selected: string | null) {
  const locked = (id: string, note: string): CanvasNode => ({
    id,
    type: 'locked',
    position: { x: 0, y: 0 },
    data: { stepId: id, note, selected: selected === id },
  });
  const steps: CanvasNode[] = definition.steps.map((step) => {
    const mine = problems.filter((p) => p.step === step.id);
    const data: StepNodeData = {
      kind: step.type,
      stepId: step.id,
      subtitle:
        step.type === 'tool'
          ? `${step.tool.name}@${step.tool.version}`
          : step.skill.name
            ? `${step.skill.name} v${step.skill.version}`
            : 'no skill yet',
      chips: step.type === 'agent' ? (step.tools ?? []).map((t) => t.name) : [],
      forEach: step.for_each,
      errors: mine
        .filter((p) => p.severity === 'error')
        .map((p) => (p.field ? `${p.field}: ${p.message}` : p.message)),
      warnings: mine.filter((p) => p.severity === 'warning').length,
      selected: selected === step.id,
    };
    return { id: `step:${step.id}`, type: 'step', position: { x: 0, y: 0 }, data };
  });
  const nodes = [
    ...LOCKED_STEPS.filter((s) => s.at === 'start').map((s) => locked(s.id, s.note)),
    ...steps,
    ...LOCKED_STEPS.filter((s) => s.at === 'end').map((s) => locked(s.id, s.note)),
  ];
  const edges: Edge[] = nodes.slice(1).map((node, index) => ({
    id: `${nodes[index]?.id}->${node.id}`,
    source: nodes[index]?.id ?? '',
    target: node.id,
    style: {
      stroke: node.data.selected ? 'var(--color-accent)' : 'var(--color-event-input)',
      strokeWidth: 2,
    },
  }));
  return { nodes, edges };
}
