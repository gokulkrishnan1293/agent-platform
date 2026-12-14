import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import { CorrectOutput } from './CorrectOutput';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test('editing a field and removing an item sends the corrected output as feedback', async () => {
  const fetch = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify({ feedback_id: 'fbk_1', revision: 1 }))),
  );
  vi.stubGlobal('fetch', fetch);
  const closed = vi.fn();
  const output = {
    findings: [
      { code: 'A', page: 3 },
      { code: 'B', page: 4 },
    ],
  };
  render(
    <QueryClientProvider client={new QueryClient()}>
      <CorrectOutput runId="run_1" output={output} collections={{ findings: 'findings' }} onClose={closed} />
    </QueryClientProvider>,
  );
  fireEvent.change(screen.getByLabelText('findings 1 page'), { target: { value: '5' } });
  fireEvent.click(screen.getByLabelText('Remove findings 2'));
  fireEvent.click(screen.getByText('Send correction'));
  await waitFor(() => expect(closed).toHaveBeenCalled());
  const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
  expect(url).toBe('/api/runs/run_1/feedback');
  expect(JSON.parse(init.body as string)).toEqual({ output: { findings: [{ code: 'A', page: 5 }] } });
});
