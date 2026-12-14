import { Position, type Node } from '@xyflow/react';
import { useState } from 'react';
import type { View } from './api';
import { traceEdges } from './edges';
import { TraceCanvas } from './TraceCanvas';
import { stepState } from './stepState';
import { TraceNode } from './TraceNode';

export function Steps({ events, select, selected, status }: View) {
  const [step, setStep] = useState('');
  const groups = new Map<string, typeof events>();
  for (const e of events) {
    if (!e.step_id) continue;
    const list = groups.get(e.step_id) ?? [];
    list.push(e);
    groups.set(e.step_id, list);
  }
  const overview = !step && groups.size > 0;
  const rows = overview
    ? [...groups.values()].flatMap((group) => group.slice(0, 1))
    : (groups.get(step) ?? events);
  const lanes = [...new Set(rows.map((e) => e.item_index))];
  const counts = new Map<number, number>();
  const nodes: Node[] = rows.map((e) => {
    const lane = overview ? 0 : lanes.indexOf(e.item_index);
    const row = counts.get(lane) ?? 0;
    counts.set(lane, row + 1);
    const same = groups.get(e.step_id ?? '') ?? [];
    const state = overview ? stepState(same, status) : undefined;
    return {
      id: e.id,
      position: overview ? { x: row * 290, y: 0 } : { x: lane * 260, y: row * 124 },
      sourcePosition: overview ? Position.Right : Position.Bottom,
      targetPosition: overview ? Position.Left : Position.Top,
      style: { width: 210, border: 0, padding: 0, background: 'transparent' },
      data: {
        live: state === 'Running',
        label: <TraceNode event={e} state={state} count={same.length} selected={selected === e.seq} />,
      },
    };
  });
  const edges = traceEdges(rows, nodes, overview, step);
  return (
    <section aria-label="Steps canvas" className="flex min-h-0 min-w-0 flex-col bg-canvas">
      {groups.size > 0 && (
        <div className="flex shrink-0 flex-wrap gap-2 border-b border-line bg-surface px-4 py-2">
          {['', ...groups.keys()].map((id) => (
            <button
              key={id}
              aria-pressed={step === id}
              className="rounded-lg px-3 py-1.5 text-xs break-all hover:bg-soft aria-pressed:bg-ink aria-pressed:text-white"
              onClick={() => {
                setStep(id);
                select(0);
              }}
            >
              {id || 'Overview'}
            </button>
          ))}
        </div>
      )}
      <TraceCanvas
        key={step}
        nodes={nodes}
        edges={edges}
        onOpen={(id) => {
          const event = rows.find((r) => r.id === id);
          if (!event) return;
          select(event.seq);
          if (overview && event.step_id) setStep(event.step_id);
        }}
      />
    </section>
  );
}
