import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import type { Run, TraceEvent } from './api';
import { describeRun } from './describeRun';
import { RunActivity } from './RunActivity';
import { stepState } from './stepState';

const run: Run = {
  id: 'run1',
  status: 'running',
  agent: 'reader',
  mode: 'playground',
  memory_mode: 'off',
  queued_at: '2026-12-14T12:00:00Z',
};
function event(seq: number, kind: string, item_index: number): TraceEvent {
  return {
    seq,
    kind,
    item_index,
    id: 'e' + seq,
    ts: run.queued_at,
    step_id: 'extract',
    run_id: run.id,
    data:
      kind === 'step_finished'
        ? { status: 'succeeded' }
        : kind === 'tool_call'
          ? { tool: 'read_page', args: { page: 5 } }
          : {},
  };
}
const trace = [
  event(1, 'step_started', 0),
  event(2, 'step_started', 4),
  event(3, 'tool_call', 4),
  event(4, 'step_finished', 4),
];

test('counts successful items once even when calls finish out of order or repeat', () => {
  const progress = describeRun(run, [...trace, event(5, 'step_finished', 4)], undefined);
  expect(progress.count).toBe(1);
  expect(progress.caption).toContain('read_page');
  expect(stepState(trace, run.status)).toBe('Running');
  expect(stepState([...trace, event(5, 'step_finished', 0)], run.status)).toBe('Complete');
  expect(stepState(trace, 'cancelled')).toBe('Stopped');
  expect(stepState([...trace, event(5, 'error', 0)], 'failed')).toBe('Error');
});

test('only counts actual output records for completed runs', () => {
  const finished = { ...run, status: 'succeeded' };
  const items = [0, 1].map((index) => ({
    index,
    item_id: String(index),
    collection: 'pages',
    producer_step: 'collect',
  }));
  expect(describeRun(finished, trace, items).headline).toBe('2 pages returned');
  expect(describeRun(finished, trace, []).headline).toBe('Run completed');
  expect(describeRun({ ...run, status: 'failed' }, trace, undefined).headline).toBe('Run failed');
});

test('expands grouped activity and keeps the selected payload open as events arrive', async () => {
  const view = render(<RunActivity events={trace} status="running" />);
  expect(screen.queryByText('read_page')).toBeNull();
  fireEvent.click(screen.getByText('extract'));
  fireEvent.click(await screen.findByText('read_page'));
  expect(await screen.findByText(/"page": 5/)).toBeVisible();
  view.rerender(<RunActivity events={[...trace, event(5, 'step_finished', 0)]} status="succeeded" />);
  expect(screen.getByText('Complete')).toBeVisible();
  expect(screen.getByText(/"page": 5/)).toBeVisible();
});
