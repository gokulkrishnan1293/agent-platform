import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { AgentsPage } from './AgentsPage';

const reader = {
  name: 'reader',
  description: 'Reads every page.',
  owner: 'local',
  created_at: '2026-12-14T10:00:00Z',
  latest_version: '0.1.0',
  versions: 1,
  draft_updated_at: null,
  draft_errors: 2,
  steps: 2,
};

afterEach(() => vi.unstubAllGlobals());

test('lists agents and creates a new one, which opens the builder', async () => {
  const fetch = vi.fn((_url: string, init?: RequestInit) => {
    if (init?.method === 'POST')
      return Promise.resolve(new Response(JSON.stringify({ ...reader, name: 'coder' })));
    return Promise.resolve(new Response(JSON.stringify([reader])));
  });
  vi.stubGlobal('fetch', fetch);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/agents']}>
        <Routes>
          <Route path="/agents" element={<AgentsPage />} />
          <Route path="/agents/:name" element={<p>builder open</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
  expect(await screen.findByRole('button', { name: 'reader' })).toBeInTheDocument();
  expect(screen.getByText('reader@0.1.0')).toBeInTheDocument();
  expect(screen.getByText('2 problems in draft')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'New agent' }));
  fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'Coder' } });
  fireEvent.click(screen.getByRole('button', { name: 'Create draft' }));
  expect(await screen.findByText(/Lowercase letters/)).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'coder' } });
  fireEvent.click(screen.getByRole('button', { name: 'Create draft' }));
  expect(await screen.findByText('builder open')).toBeInTheDocument();
  const post = fetch.mock.calls.find(([, init]) => init?.method === 'POST');
  expect(JSON.parse(String(post?.[1]?.body))).toEqual({ name: 'coder', description: '' });
});
