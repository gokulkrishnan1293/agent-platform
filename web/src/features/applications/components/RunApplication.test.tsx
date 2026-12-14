import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';
import type { Application } from '../types';
import { runBlocked, uiCaseKey } from '../run';
import { RunApplication } from './RunApplication';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const app = (patch: Partial<Application> = {}): Application => ({
  id: 'app_01ABC',
  name: 'claims',
  description: null,
  status: 'active',
  created_at: '2026-12-14T10:00:00Z',
  agents: [],
  live_version: '0.2.0',
  draft: null,
  ...patch,
});

test('Run is disabled with a reason when nothing is live or the application is paused', () => {
  expect(runBlocked(app())).toBeNull();
  expect(runBlocked(app({ live_version: null }))).toMatch(/publish a version/);
  expect(runBlocked(app({ status: 'paused' }))).toMatch(/paused/);
});

test('the case key is prefilled from the date and time', () => {
  expect(uiCaseKey(new Date('2026-12-14T15:30:12Z'))).toBe('ui-20261214-153012');
});

test('runs the live version with the input and case key, then opens the run', async () => {
  const definition = {
    input_schema: { type: 'object', properties: { note: { type: 'string' } }, required: ['note'] },
  };
  const fetch = vi.fn((url: string) => {
    const body = url.includes('/versions/') ? { version: '0.2.0', definition } : { run_id: 'run_9' };
    return Promise.resolve(new Response(JSON.stringify(body)));
  });
  vi.stubGlobal('fetch', fetch);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <Routes>
          <Route path="/" element={<RunApplication application={app()} />} />
          <Route path="/runs/:id" element={<p>inspector</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
  fireEvent.click(screen.getByRole('button', { name: 'Run' }));
  fireEvent.change(await screen.findByLabelText(/note/), { target: { value: 'Chest pain' } });
  fireEvent.change(screen.getByLabelText('Case key'), { target: { value: 'case-7' } });
  fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Run' }));
  await waitFor(() => expect(screen.getByText('inspector')).toBeTruthy());
  const [url, init] = fetch.mock.calls.at(-1) as unknown as [string, RequestInit];
  expect(url).toBe('/api/applications/claims/runs');
  expect(JSON.parse(init.body as string)).toEqual({ input: { note: 'Chest pain' }, case_key: 'case-7' });
});
