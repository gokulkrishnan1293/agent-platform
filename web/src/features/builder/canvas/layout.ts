import { Position, type Edge } from '@xyflow/react';
import type ELK from 'elkjs/lib/elk.bundled.js';

import { NODE_HEIGHT, NODE_WIDTH } from '../nodes/nodeData';
import type { CanvasNode } from './toGraph';

let elk: InstanceType<typeof ELK> | undefined;
const OPTIONS = {
  'elk.algorithm': 'layered',
  'elk.direction': 'RIGHT',
  'elk.spacing.nodeNode': '32',
  'elk.layered.spacing.nodeNodeBetweenLayers': '40',
};

/** Positions from ELK, left to right or stacked for narrow viewports. Users never place boxes; the layout is derived (0011). */
export async function layout(nodes: CanvasNode[], edges: Edge[], vertical = false): Promise<CanvasNode[]> {
  elk ??= new (await import('elkjs/lib/elk.bundled.js')).default();
  const graph = await elk.layout({
    id: 'root',
    layoutOptions: vertical
      ? { ...OPTIONS, 'elk.direction': 'DOWN', 'elk.layered.spacing.nodeNodeBetweenLayers': '30' }
      : OPTIONS,
    children: nodes.map((node) => ({
      id: node.id,
      width: NODE_WIDTH,
      height: node.type === 'locked' ? 56 : NODE_HEIGHT,
    })),
    edges: edges.map((edge) => ({ id: edge.id, sources: [edge.source], targets: [edge.target] })),
  });
  const placed = new Map((graph.children ?? []).map((child) => [child.id, child]));
  return nodes.map((node) => {
    const at = placed.get(node.id);
    return {
      ...node,
      sourcePosition: vertical ? Position.Bottom : Position.Right,
      targetPosition: vertical ? Position.Top : Position.Left,
      position: { x: at?.x ?? 0, y: at?.y ?? 0 },
    } as CanvasNode;
  });
}
