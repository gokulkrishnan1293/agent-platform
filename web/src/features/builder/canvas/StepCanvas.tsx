import { Background, Controls, ReactFlow } from '@xyflow/react';
import { type KeyboardEvent, useEffect, useMemo, useState } from 'react';

import type { AgentDefinition } from '../../../lib/contracts';
import type { Problem } from '../../agents';
import { nodeTypes } from '../nodes/nodeTypes';
import { layout } from './layout';
import { type CanvasNode, toGraph } from './toGraph';

type Props = {
  definition: AgentDefinition;
  problems: Problem[];
  selected: string | null;
  onSelect: (id: string | null) => void;
  onDelete?: (id: string) => void;
};

const stepIdOf = (node: CanvasNode) => node.data.stepId;

/** The agent's steps, laid out by ELK. Arrow keys move the selection; Delete removes an unlocked step. */
export function StepCanvas({ definition, problems, selected, onSelect, onDelete }: Props) {
  const graph = useMemo(() => toGraph(definition, problems, selected), [definition, problems, selected]);
  const [nodes, setNodes] = useState<CanvasNode[]>([]);
  useEffect(() => {
    let live = true;
    void layout(graph.nodes, graph.edges).then((placed) => live && setNodes(placed));
    return () => {
      live = false;
    };
  }, [graph]);

  const onKeyDown = (event: KeyboardEvent) => {
    const order = graph.nodes.map(stepIdOf);
    const at = selected ? order.indexOf(selected) : -1;
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      const next = order[Math.min(order.length - 1, Math.max(0, at + (event.key === 'ArrowRight' ? 1 : -1)))];
      onSelect(next ?? null);
      event.preventDefault();
    } else if ((event.key === 'Delete' || event.key === 'Backspace') && selected && onDelete) {
      if (definition.steps.some((step) => step.id === selected)) onDelete(selected);
    }
  };

  return (
    <div
      tabIndex={0}
      role="application"
      aria-label="Agent steps canvas. Arrow keys select steps; Delete removes the selected step."
      onKeyDown={onKeyDown}
      className="h-full min-h-[28rem] rounded-xl border border-line bg-card outline-none focus-visible:ring-2 focus-visible:ring-accent"
    >
      <ReactFlow
        nodes={nodes}
        edges={graph.edges}
        nodeTypes={nodeTypes}
        nodesDraggable={false}
        nodesConnectable={false}
        deleteKeyCode={null}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        onNodeClick={(_, node) => onSelect(stepIdOf(node as CanvasNode))}
        onPaneClick={() => onSelect(null)}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={22} />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
