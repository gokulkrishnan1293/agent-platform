import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { RunsPage } from './RunsPage';

const now = new Date().toISOString();
const base = { memory_mode: 'on', queued_at: now };
const workflow = { ...base, id: 'run_wf', mode: 'application', status: 'running', case_key: 'case-7' };
const failed = {
  ...base,
  id: 'run_pg',
  mode: 'playground',
  status: 'failed',
  agent: 'reader',
  agent_version: '0.1.0',
};
const child = {
  ...workflow,
  id: 'run_child',
  agent: 'reader',
  parent_run_id: 'run_wf',
  parent_step_id: 'read',
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test('counts runs by status, filters by chip and expands a workflow run to its child runs', async () => {
  const fetch = vi.fn((url: string) =>
    Promise.resolve(
      new Response(JSON.stringify(url.includes('parent_run_id') ? [child] : [workflow, failed])),
    ),
  );
  vi.stubGlobal('fetch', fetch);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <RunsPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
  expect(await screen.findByText('Today')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'All 2' })).toHaveAttribute('aria-pressed', 'true');
  fireEvent.click(screen.getByRole('button', { name: 'Failed 1' }));
  expect(screen.queryByText(/Workflow ·/)).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'All 2' }));
  fireEvent.click(screen.getByRole('button', { name: 'Show child runs of run_wf' }));
  expect(await screen.findByText(/step read/)).toBeInTheDocument();
  expect(fetch).toHaveBeenCalledWith(expect.stringContaining('parent_run_id=run_wf'), expect.anything());
});
