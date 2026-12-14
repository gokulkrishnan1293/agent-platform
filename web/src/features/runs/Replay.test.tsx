import { fireEvent, render, screen } from '@testing-library/react';
import { useState } from 'react';
import { test, expect } from 'vitest';
import { Replay } from './Replay';
import { Timeline } from './Timeline';
import { EventDetail } from './EventDetail';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const events = ['step_started', 'model_call', 'step_finished'].map((kind, i) => ({
  id: 'evt_' + i,
  run_id: 'run_1',
  seq: i + 1,
  ts: '2026-12-14T12:00:00Z',
  step_id: 'read',
  kind,
  data:
    i === 1 ? { model: 'test', context: { skill: 10, inputs: 25 }, decision_summary: 'Reading page' } : {},
}));

function Player() {
  const [selected, select] = useState(1);
  return <Replay events={events} selected={selected} select={select} />;
}

test('scrubs, steps with the keyboard and restarts', () => {
  render(<Player />);
  fireEvent.keyDown(document.body, { key: 'ArrowRight' });
  expect(screen.getByText('2 / 3')).toBeVisible();
  fireEvent.change(screen.getByRole('slider'), { target: { value: 3 } });
  fireEvent.click(screen.getByText('Restart'));
  expect(screen.getByText('1 / 3')).toBeVisible();
  fireEvent.click(screen.getByText('Pause'));
  expect(screen.getByText('Play')).toBeVisible();
});

test('filters the timeline and opens a model context breakdown', () => {
  const client = new QueryClient();
  function Trace() {
    const [selected, select] = useState(0);
    const event = events[selected - 1];
    return (
      <>
        <Timeline events={events} selected={selected} select={select} />
        {event && <EventDetail event={event} start={event.ts} close={() => select(0)} />}
      </>
    );
  }
  render(
    <QueryClientProvider client={client}>
      <Trace />
    </QueryClientProvider>,
  );
  fireEvent.click(screen.getByRole('button', { name: 'model call · 1' }));
  expect(screen.queryByText(/#1 · step started/)).toBeNull();
  fireEvent.click(screen.getByText('#2 · test'));
  expect(screen.getByText('Reading page')).toBeVisible();
  expect(screen.getByText('25')).toBeVisible();
  fireEvent.click(screen.getByLabelText('Close event details'));
  expect(screen.queryByText('Reading page')).toBeNull();
});
