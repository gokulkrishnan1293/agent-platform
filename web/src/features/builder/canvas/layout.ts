import type { Edge } from '@xyflow/react';
import ELK from 'elkjs/lib/elk.bundled.js';

import { NODE_HEIGHT, NODE_WIDTH } from '../nodes/nodeData';
import type { CanvasNode } from './toGraph';

const elk = new ELK();
const OPTIONS = {
  'elk.algorithm': 'layered',
  'elk.direction': 'RIGHT',
  'elk.spacing.nodeNode': '32',
  'elk.layered.spacing.nodeNodeBetweenLayers': '40',
};

/** Positions from ELK, left to right. Users never place boxes; the layout is derived (0011). */
export async function layout(nodes: CanvasNode[], edges: Edge[]): Promise<CanvasNode[]> {
  const graph = await elk.layout({
    id: 'root',
    layoutOptions: OPTIONS,
    children: nodes.map((node) => ({ id: node.id, width: NODE_WIDTH, height: NODE_HEIGHT })),
    edges: edges.map((edge) => ({ id: edge.id, sources: [edge.source], targets: [edge.target] })),
  });
  const placed = new Map((graph.children ?? []).map((child) => [child.id, child]));
  return nodes.map((node) => {
    const at = placed.get(node.id);
    return { ...node, position: { x: at?.x ?? 0, y: at?.y ?? 0 } } as CanvasNode;
  });
}
