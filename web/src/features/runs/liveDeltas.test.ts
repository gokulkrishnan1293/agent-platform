import { expect, test } from 'vitest';
import type { TraceEvent } from './api';
import { addDelta, settle, type Delta } from './liveDeltas';

const delta = (turn: number, parts: Delta['parts'], run_id = 'run_a'): Delta => ({
  run_id,
  step_id: 'answer',
  item_index: null,
  turn,
  parts,
});

test('fragments merge by kind and tool call, and a newer turn replaces the finished one', () => {
  let calls = addDelta([], delta(1, [{ type: 'reasoning', text: 'think ' }]));
  calls = addDelta(
    calls,
    delta(1, [
      { type: 'reasoning', text: 'hard' },
      { type: 'text', text: 'Checking' },
    ]),
  );
  calls = addDelta(calls, delta(1, [{ type: 'tool_args', call: 0, tool: 'submit_output', text: '{"a"' }]));
  calls = addDelta(calls, delta(1, [{ type: 'tool_args', call: 0, tool: null, text: ': 1}' }]));
  expect(calls).toHaveLength(1);
  expect(calls[0]?.parts).toEqual([
    { type: 'reasoning', text: 'think hard' },
    { type: 'text', text: 'Checking' },
    { type: 'tool_args', call: 0, tool: 'submit_output', text: '{"a": 1}' },
  ]);
  calls = addDelta(calls, delta(1, [{ type: 'text', text: 'x' }], 'run_child'));
  calls = addDelta(calls, delta(2, [{ type: 'text', text: 'next' }]));
  expect(calls.map((c) => [c.run_id, c.turn])).toEqual([
    ['run_child', 1],
    ['run_a', 2],
  ]);
});

test('the saved model_call event settles its live call only', () => {
  const calls = addDelta(addDelta([], delta(1, [])), delta(1, [], 'run_child'));
  const event = {
    id: 'evt',
    run_id: 'run_a',
    seq: 4,
    kind: 'model_call',
    ts: '',
    step_id: 'answer',
    data: { turn: 1 },
  } as TraceEvent;
  expect(settle(calls, event).map((c) => c.run_id)).toEqual(['run_child']);
  expect(settle(calls, { ...event, kind: 'tool_call' })).toBe(calls);
});
