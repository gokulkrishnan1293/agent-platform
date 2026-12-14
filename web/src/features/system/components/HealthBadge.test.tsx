import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { HealthBadge } from './HealthBadge';

const database = { server_version: '16.4', pgvector_version: '0.8.0', migration: '0000', error: null };

function renderWith(status: number, body: unknown) {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status })));
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <HealthBadge />
    </QueryClientProvider>,
  );
}

afterEach(() => vi.unstubAllGlobals());

test('shows a healthy database', async () => {
  renderWith(200, { status: 'ok', database: { ...database, ok: true } });
  expect(await screen.findByText('Database ok')).toBeInTheDocument();
});

test('shows a degraded database from a 503', async () => {
  renderWith(503, { status: 'degraded', database: { ...database, ok: false, error: 'OperationalError' } });
  expect(await screen.findByText('Database down')).toBeInTheDocument();
});

test('shows an unreachable API', async () => {
  renderWith(502, 'Bad Gateway');
  expect(await screen.findByText('API unreachable')).toBeInTheDocument();
});
