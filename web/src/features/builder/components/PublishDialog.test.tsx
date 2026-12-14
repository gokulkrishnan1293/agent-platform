import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { PublishDialog } from './PublishDialog';

const changes = (gate: object) => ({
  base_version: '1.0.0',
  proposed_version: '1.1.0',
  breaking: [],
  steps_added: [],
  steps_removed: [],
  skills: [],
  tools_added: [],
  tools_removed: [],
  model: null,
  blocking: [],
  model_check: 'skipped',
  gate,
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function open(gate: object) {
  const fetch = vi.fn((_url: string, init?: RequestInit) =>
    Promise.resolve(new Response(JSON.stringify(init?.method === 'POST' ? {} : changes(gate)))),
  );
  vi.stubGlobal('fetch', fetch);
  render(
    <QueryClientProvider client={new QueryClient()}>
      <PublishDialog name="coder" onClose={() => undefined} />
    </QueryClientProvider>,
  );
  return fetch;
}

test('an agent without a gate publishes only once ungated is confirmed, and says so', async () => {
  const fetch = open({ configured: false, passed: false, reason: 'no eval gate is configured', rows: [] });
  const publish = await screen.findByRole('button', { name: 'Publish 1.1.0' });
  expect(publish).toBeDisabled();
  fireEvent.click(screen.getByLabelText(/Publish without an eval gate/));
  fireEvent.click(publish);
  const post = () => fetch.mock.calls.find(([, init]) => init?.method === 'POST');
  await waitFor(() => expect(post()).toBeDefined());
  const body = JSON.parse(String(post()?.[1]?.body)) as { ungated: boolean };
  expect(body.ungated).toBe(true);
});

test('a draft below its gate cannot be published', async () => {
  const row = { metric: 'f1.findings', value: 0.5, minimum: 0.9, baseline: null, passed: false };
  open({
    configured: true,
    passed: false,
    eval_set: 'golden',
    reason: 'below the gate on f1.findings',
    rows: [row],
  });
  expect(await screen.findByText('Gate not met')).toBeInTheDocument();
  expect(screen.getByText('0.50')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Publish 1.1.0' })).toBeDisabled();
});
