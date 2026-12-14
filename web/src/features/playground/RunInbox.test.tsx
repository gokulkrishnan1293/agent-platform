import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';
import type { Run } from '../runs';
import { RunInbox } from './RunInbox';

afterEach(() => vi.unstubAllGlobals());

test('switching session runs closes the previous stream and resets the output', async () => {
  const closed = vi.fn();
  class Source extends EventTarget {
    close = closed;
  }
  vi.stubGlobal('EventSource', Source);
  const runs: Run[] = ['recent', 'older'].map((id) => ({
    id,
    agent: 'reader',
    agent_version: 'draft',
    mode: 'playground',
    memory_mode: 'off',
    status: 'succeeded',
    queued_at: '2026-12-14T12:00:00Z',
    output: 'Output for ' + id,
  }));
  const client = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } });
  for (const run of runs) client.setQueryData(['run', run.id], run);
  render(
    <MemoryRouter>
      <QueryClientProvider client={client}>
        <RunInbox runs={runs} />
      </QueryClientProvider>
    </MemoryRouter>,
  );
  expect(screen.getByText('Output for recent')).toBeVisible();
  fireEvent.click(screen.getByRole('button', { name: /older/ }));
  expect(closed).toHaveBeenCalledOnce();
  expect(screen.getByText('Output for older')).toBeVisible();
  expect(screen.queryByText('Output for recent')).toBeNull();
  expect(screen.getByRole('link', { name: /Open run/ })).toHaveAttribute('href', '/runs/older');
});
