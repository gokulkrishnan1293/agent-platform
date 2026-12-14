import { LockKeyhole } from 'lucide-react';
import { Handle, type Node, type NodeProps, Position } from '@xyflow/react';

import type { LockedNodeData } from './nodeData';

/** A step the runtime adds: drawn with a filled border, inspectable, never removable. */
export function LockedNode({
  data,
  sourcePosition,
  targetPosition,
}: NodeProps<Node<LockedNodeData, 'locked'>>) {
  const ring = data.selected ? 'ring-2 ring-accent ring-offset-2' : '';
  return (
    <div
      className={`flex h-14 w-[232px] items-center gap-2 rounded-xl border-2 border-chip bg-soft px-3 ${ring}`}
    >
      <Handle type="target" position={targetPosition ?? Position.Left} className="bg-line!" />
      <LockKeyhole aria-hidden size={15} className="text-muted" />
      <span className="sr-only">Locked runtime step</span>
      <span className="font-mono text-sm text-muted">{data.stepId}</span>
      <Handle type="source" position={sourcePosition ?? Position.Right} className="bg-line!" />
    </div>
  );
}
