import { Cpu, Wrench } from 'lucide-react';
import { Handle, type Node, type NodeProps, Position } from '@xyflow/react';

import type { StepNodeData } from './nodeData';

const KIND = {
  tool: { border: 'border-event-input', label: 'tool step' },
  agent: { border: 'border-event-model', label: 'agent step' },
} as const;

/** A tool step (grey) or agent step (green); `for_each` steps draw stacked; problems turn it red. */
export function StepNode({ data, sourcePosition, targetPosition }: NodeProps<Node<StepNodeData, 'step'>>) {
  const kind = KIND[data.kind];
  const Icon = data.kind === 'agent' ? Cpu : Wrench;
  const border =
    data.errors.length > 0
      ? 'border-event-error'
      : data.changed
        ? 'border-dashed border-event-evidence border-2'
        : kind.border;
  const ring = data.selected ? 'ring-4 ring-accent/20' : '';
  const stack = data.forEach
    ? 'shadow-[4px_4px_0_-1px_var(--color-surface),4px_4px_0_0_var(--color-line)]'
    : 'shadow-sm';
  return (
    <div
      className={`flex h-[112px] w-[232px] flex-col gap-1 rounded-2xl border bg-surface px-4 py-3 ${border} ${ring} ${stack}`}
      title={data.errors.join('\n') || (data.changed ? 'Changed vs live: ' + data.changed : undefined)}
    >
      <Handle
        type="target"
        position={targetPosition ?? Position.Left}
        className="size-2.5! border-2! border-accent! bg-surface!"
      />
      <div className="flex items-center justify-between text-[11px] font-medium tracking-wide text-muted uppercase">
        <span className={`inline-flex items-center gap-1.5 ${data.kind === 'agent' ? 'text-accent' : ''}`}>
          <Icon size={15} aria-hidden />
          {kind.label}
        </span>
        {data.errors.length > 0 && (
          <span className="text-danger">
            {data.errors.length} error{data.errors.length > 1 ? 's' : ''}
          </span>
        )}
        {data.errors.length === 0 && data.changed && <span className="text-warn-ink">changed</span>}
        {data.errors.length === 0 && !data.changed && data.warnings > 0 && (
          <span className="text-warn">{data.warnings} warning</span>
        )}
      </div>
      <span className="truncate text-base font-semibold tracking-tight">{data.stepId}</span>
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
      <Handle
        type="source"
        position={sourcePosition ?? Position.Right}
        className="size-2.5! border-2! border-accent! bg-surface!"
      />
    </div>
  );
}
