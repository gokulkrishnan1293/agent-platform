import { Handle, type Node, type NodeProps, Position } from '@xyflow/react';

import type { LockedNodeData } from './nodeData';

/** A step the runtime adds: drawn with a filled border, inspectable, never removable. */
export function LockedNode({ data }: NodeProps<Node<LockedNodeData, 'locked'>>) {
  const ring = data.selected ? 'ring-2 ring-accent ring-offset-2' : '';
  return (
    <div
      className={`flex h-[112px] w-[232px] flex-col justify-center gap-1 rounded-lg border-4 border-chip bg-soft px-3 ${ring}`}
    >
      <Handle type="target" position={Position.Left} className="bg-line!" />
      <span className="text-[10px] tracking-wide text-muted uppercase">locked · runtime</span>
      <span className="font-mono text-sm text-ink-2">{data.stepId}</span>
      <Handle type="source" position={Position.Right} className="bg-line!" />
    </div>
  );
}
