import { Background, Controls, ReactFlow } from '@xyflow/react';
import { type KeyboardEvent, useEffect, useMemo, useState } from 'react';

import type { ApplicationDefinition } from '../../../lib/contracts';
import type { Problem } from '../../agents';
import { layout } from '../../builder/canvas/layout';
import type { CanvasNode } from '../../builder/canvas/toGraph';
import { nodeTypes } from '../../builder/nodes/nodeTypes';
import { stepOf, toWorkflowGraph } from './toWorkflowGraph';

type Props = {
  definition: ApplicationDefinition;
  problems: Problem[];
  selected: string | null;
  onSelect: (id: string | null) => void;
  /** Steps changed against the live version, with what changed: drawn dashed amber. */
  changes?: Record<string, string>;
  /** Editing: drawing an edge adds the source to the target's `after`; double-clicking one removes it. */
  onConnect?: (source: string, target: string) => void;
  onDisconnect?: (source: string, target: string) => void;
  onDelete?: (id: string) => void;
};

/** The workflow top to bottom: steps that wait for the same step sit side by side. */
export function WorkflowCanvas({
  definition,
  problems,
  selected,
  onSelect,
  changes,
  onConnect,
  onDisconnect,
  onDelete,
}: Props) {
  const graph = useMemo(
    () => toWorkflowGraph(definition, problems, selected, changes),
    [definition, problems, selected, changes],
  );
  const [nodes, setNodes] = useState<CanvasNode[]>([]);
  useEffect(() => {
    let live = true;
    void layout(graph.nodes, graph.edges, true).then((placed) => live && setNodes(placed));
    return () => {
      live = false;
    };
  }, [graph]);
  const onKeyDown = (event: KeyboardEvent) => {
    const order = definition.steps.map((s) => s.id);
    const at = selected ? order.indexOf(selected) : -1;
    const forward = event.key === 'ArrowRight' || event.key === 'ArrowDown';
    if (forward || event.key === 'ArrowLeft' || event.key === 'ArrowUp') {
      onSelect(order[Math.min(order.length - 1, Math.max(0, at + (forward ? 1 : -1)))] ?? null);
      event.preventDefault();
    } else if ((event.key === 'Delete' || event.key === 'Backspace') && selected && onDelete) {
      onDelete(selected);
    }
  };
  return (
    <div
      tabIndex={0}
      role="application"
      aria-label="Workflow canvas. Arrow keys select steps; Delete removes the selected step; drag from a step to another to make it wait."
      onKeyDown={onKeyDown}
      className="h-full min-h-[28rem] bg-canvas outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-inset"
    >
      {!!nodes.length && (
        <ReactFlow
          key={nodes.length}
          nodes={nodes}
          edges={graph.edges}
          nodeTypes={nodeTypes}
          nodesDraggable={false}
          nodesConnectable={!!onConnect}
          deleteKeyCode={null}
          fitView
          minZoom={0.1}
          fitViewOptions={{ padding: 0.12, maxZoom: 1.15 }}
          onConnect={(c) => {
            const [source, target] = [stepOf(c.source), stepOf(c.target)];
            if (source && target && onConnect) onConnect(source, target);
          }}
          onEdgeDoubleClick={(_, edge) => {
            const [source, target] = [stepOf(edge.source), stepOf(edge.target)];
            if (source && target && onDisconnect) onDisconnect(source, target);
          }}
          onNodeClick={(_, node) => onSelect(stepOf(node.id))}
          onPaneClick={() => onSelect(null)}
        >
          <Background gap={22} size={1.15} color="var(--color-dot)" />
          <Controls showInteractive={false} />
        </ReactFlow>
      )}
    </div>
  );
}
