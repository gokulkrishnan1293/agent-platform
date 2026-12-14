import { Handle, type Node, type NodeProps, Position } from '@xyflow/react';

import type { StepNodeData } from './nodeData';

const KIND = {
  tool: { border: 'border-event-input', label: 'tool step' },
  agent: { border: 'border-event-model', label: 'agent step' },
} as const;

/** A tool step (grey) or agent step (green); `for_each` steps draw stacked; problems turn it red. */
export function StepNode({ data }: NodeProps<Node<StepNodeData, 'step'>>) {
  const kind = KIND[data.kind];
  const border = data.errors.length > 0 ? 'border-event-error' : kind.border;
  const ring = data.selected ? 'ring-2 ring-accent ring-offset-2' : '';
  const stack = data.forEach
    ? 'shadow-[4px_4px_0_-1px_var(--color-surface),4px_4px_0_0_var(--color-line)]'
    : '';
  return (
    <div
      className={`flex h-[112px] w-[232px] flex-col gap-1 rounded-lg border-2 bg-surface px-3 py-2 ${border} ${ring} ${stack}`}
      title={data.errors.join('\n') || undefined}
    >
      <Handle type="target" position={Position.Left} className="bg-line!" />
      <div className="flex items-center justify-between text-[10px] tracking-wide text-muted uppercase">
        <span>{kind.label}</span>
        {data.errors.length > 0 && (
          <span className="text-danger">
            {data.errors.length} error{data.errors.length > 1 ? 's' : ''}
          </span>
        )}
        {data.errors.length === 0 && data.warnings > 0 && (
          <span className="text-warn">{data.warnings} warning</span>
        )}
      </div>
      <span className="truncate font-mono text-sm font-medium">{data.stepId}</span>
      <span className="truncate font-mono text-xs text-muted">{data.subtitle}</span>
      <div className="flex gap-1 overflow-hidden">
        {data.forEach && (
          <span className="truncate font-mono text-[10px] text-link">for_each {data.forEach}</span>
        )}
        {data.chips.map((chip) => (
          <span key={chip} className="rounded-full bg-link-soft px-1.5 font-mono text-[10px] text-link-ink">
            {chip}
          </span>
        ))}
      </div>
      <Handle type="source" position={Position.Right} className="bg-line!" />
    </div>
  );
}
