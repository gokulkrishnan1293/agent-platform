import { Background, Controls, ReactFlow } from '@xyflow/react';
import { type KeyboardEvent, useEffect, useMemo, useRef, useState } from 'react';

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
  const pane = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(0);
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) => setWidth(entry?.contentRect.width ?? 0));
    if (pane.current) observer.observe(pane.current);
    return () => observer.disconnect();
  }, []);
  const vertical = width < graph.nodes.length * 205;
  const [nodes, setNodes] = useState<CanvasNode[]>([]);
  useEffect(() => {
    let live = true;
    void layout(graph.nodes, graph.edges, vertical).then((placed) => live && setNodes(placed));
    return () => {
      live = false;
    };
  }, [graph, vertical]);

  const onKeyDown = (event: KeyboardEvent) => {
    const order = graph.nodes.map(stepIdOf);
    const at = selected ? order.indexOf(selected) : -1;
    const forward = event.key === 'ArrowRight' || event.key === 'ArrowDown';
    if (forward || event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
      const next = order[Math.min(order.length - 1, Math.max(0, at + (forward ? 1 : -1)))];
      onSelect(next ?? null);
      event.preventDefault();
    } else if ((event.key === 'Delete' || event.key === 'Backspace') && selected && onDelete) {
      if (definition.steps.some((step) => step.id === selected)) onDelete(selected);
    }
  };

  return (
    <div
      ref={pane}
      tabIndex={0}
      role="application"
      aria-label="Agent steps canvas. Arrow keys select steps; Delete removes the selected step."
      onKeyDown={onKeyDown}
      className="h-full min-h-[28rem] bg-canvas outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-inset"
    >
      {!!nodes.length && (
        <ReactFlow
          key={String(vertical) + nodes.length}
          nodes={nodes}
          edges={graph.edges}
          nodeTypes={nodeTypes}
          nodesDraggable={false}
          nodesConnectable={false}
          deleteKeyCode={null}
          fitView
          minZoom={0.1}
          fitViewOptions={{ padding: 0.12, maxZoom: 1.15 }}
          onNodeClick={(_, node) => onSelect(stepIdOf(node as CanvasNode))}
          onPaneClick={() => onSelect(null)}
        >
          <Background gap={22} size={1.15} color="var(--color-dot)" />
          <Controls showInteractive={false} />
        </ReactFlow>
      )}
    </div>
  );
}
