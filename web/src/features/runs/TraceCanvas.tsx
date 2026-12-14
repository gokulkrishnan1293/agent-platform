import {
  useReactFlow,
  useNodesInitialized,
  Background,
  Controls,
  ReactFlow,
  type Edge,
  type Node,
  type XYPosition,
} from '@xyflow/react';
import { useEffect, useState } from 'react';

function FitNodes({ count }: { count: number }) {
  const ready = useNodesInitialized();
  const { fitView } = useReactFlow();
  useEffect(() => {
    if (ready) void fitView({ maxZoom: 1.1 });
  }, [count, ready, fitView]);
  return null;
}

type Props = { nodes: Node[]; edges: Edge[]; onOpen: (id: string) => void };

// Fit as the trace grows until the user takes control of the viewport.
export function TraceCanvas({ nodes, edges, onOpen }: Props) {
  const [positions, setPositions] = useState<Record<string, XYPosition>>({});
  const [manual, setManual] = useState(false);
  return (
    <div className="h-[clamp(24rem,55vh,46rem)]">
      <ReactFlow
        nodes={nodes.map((n) => ({ ...n, position: positions[n.id] ?? n.position }))}
        edges={edges}
        fitView
        minZoom={0.1}
        fitViewOptions={{ maxZoom: 1.1 }}
        nodesConnectable={false}
        deleteKeyCode={null}
        onNodeClick={(_, node) => onOpen(node.id)}
        onMoveStart={(event) => {
          if (event) setManual(true);
        }}
        onNodeDragStart={() => setManual(true)}
        onNodesChange={(changes) => {
          const moved = changes.getByType('position');
          if (moved.length)
            setPositions((prev) => {
              const next = { ...prev };
              for (const c of moved) if (c.position) next[c.id] = c.position;
              return next;
            });
        }}
      >
        <Background gap={22} size={1.15} color="var(--color-dot)" />
        <Controls
          showInteractive={false}
          onZoomIn={() => setManual(true)}
          onZoomOut={() => setManual(true)}
          onFitView={() => setManual(false)}
        />
        {!manual && <FitNodes count={nodes.length} />}
      </ReactFlow>
    </div>
  );
}
