import type { Edge, Node } from '@xyflow/react';
import type { TraceEvent } from './api';
export function traceEdges(rows: TraceEvent[], nodes: Node[], overview: boolean, step: string): Edge[] {
  return rows.flatMap((e, i) => {
    const parent =
      !overview && e.parent_id && nodes.some((n) => n.id === e.parent_id)
        ? e.parent_id
        : overview || !step
          ? rows[i - 1]?.id
          : undefined;
    const repeat =
      !overview && e.kind === 'tool_call' && rows.slice(0, i).some((x) => x.data.tool === e.data.tool);
    return parent
      ? [
          {
            id: 'to-' + e.id,
            source: parent,
            target: e.id,
            type: 'smoothstep',
            animated: nodes[i]?.data.live === true,
            style: repeat
              ? { stroke: 'var(--color-link)', strokeDasharray: '5 4' }
              : {
                  stroke: nodes[i]?.data.live ? 'var(--color-accent)' : 'var(--color-event-input)',
                  strokeWidth: 2,
                },
            label: repeat ? String(e.data.args?.page ?? e.data.result_summary ?? '') : undefined,
          },
        ]
      : [];
  });
}
