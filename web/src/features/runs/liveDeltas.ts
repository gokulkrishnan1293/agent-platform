import type { TraceEvent } from './api';

/** One fragment of a streaming model call (docs/08-runs-and-events.md#streaming). */
export type DeltaPart = {
  type: 'reasoning' | 'text' | 'tool_args';
  text: string;
  call?: number;
  tool?: string | null;
};
export type Delta = {
  run_id: string;
  step_id: string;
  item_index: number | null;
  turn: number;
  parts: DeltaPart[];
};
/** A model call still streaming: its fragments so far, merged by kind (and tool call). */
export type LiveCall = Omit<Delta, 'parts'> & { key: string; parts: DeltaPart[] };

const place = (d: Pick<Delta, 'run_id' | 'step_id' | 'item_index'>) =>
  [d.run_id, d.step_id, d.item_index ?? ''].join('|');

function merge(parts: DeltaPart[], part: DeltaPart): DeltaPart[] {
  const last = parts.at(-1);
  if (last && last.type === part.type && last.call === part.call) {
    return [...parts.slice(0, -1), { ...last, text: last.text + part.text, tool: last.tool ?? part.tool }];
  }
  return [...parts, part];
}

/** Adds a delta. A newer turn in the same run, step and item means the earlier call has finished. */
export function addDelta(calls: LiveCall[], delta: Delta): LiveCall[] {
  const key = place(delta) + '|' + delta.turn;
  const kept = calls.filter((c) => place(c) !== place(delta) || c.turn >= delta.turn);
  const found = kept.find((c) => c.key === key);
  const start: LiveCall = found ?? { ...delta, key, parts: [] };
  const next = { ...start, parts: delta.parts.reduce(merge, start.parts) };
  return found ? kept.map((c) => (c.key === key ? next : c)) : [...kept, next];
}

/** Drops the live call a saved model_call event now records. */
export function settle(calls: LiveCall[], event: TraceEvent): LiveCall[] {
  if (event.kind !== 'model_call') return calls;
  const where = { run_id: event.run_id, step_id: event.step_id ?? '', item_index: event.item_index ?? null };
  return calls.filter((c) => place(c) !== place(where) || c.turn > (event.data.turn ?? Infinity));
}
