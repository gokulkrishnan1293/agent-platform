import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { ToolsPage } from './ToolsPage';

const metrics = { calls_7d: 3, p50_ms: 12, error_rate: 0, degraded: false };
const item = { name: 'read_page', description: 'Return the text of one page.', latest_version: '1.0.0' };
const catalog = [
  { ...item, versions: ['1.0.0'], tags: ['documents'], side_effects: 'none', status: 'active' },
].map((row) => ({ ...row, code_changed: false, agents_using: 0, metrics }));
const inputSchema = {
  type: 'object',
  required: ['document_id', 'page'],
  properties: { document_id: { type: 'string' }, page: { type: 'integer', minimum: 1 } },
};
const version = { version: '1.0.0', description: item.description, tags: [], side_effects: 'none' };
const detail = {
  name: 'read_page',
  versions: [
    {
      ...version,
      status: 'active',
      input_schema: inputSchema,
      output_schema: {},
      code_hash: 'a',
      agents_using: [],
    },
  ],
  recent_calls: [],
};
const result = {
  run_id: 'run_1',
  status: 'succeeded',
  output: { text: 'Lab results' },
  error: null,
  duration_ms: 4,
};

function respond(url: string, init?: RequestInit) {
  const body = url.endsWith('/test') ? result : url.endsWith('/tools') ? catalog : detail;
  if (url.endsWith('/test'))
    expect(JSON.parse(String(init?.body))).toEqual({ input: { document_id: 'doc_1', page: 2 } });
  return Promise.resolve(new Response(JSON.stringify(body)));
}

afterEach(() => vi.unstubAllGlobals());

test('lists tools, opens one and runs Try it', async () => {
  vi.stubGlobal('fetch', vi.fn(respond));
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/tools']}>
        <ToolsPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
  fireEvent.click(await screen.findByRole('button', { name: 'read_page' }));
  expect(await screen.findByRole('dialog', { name: 'Tool read_page' })).toBeInTheDocument();
  fireEvent.click(await screen.findByRole('button', { name: 'Run' }));
  expect(await screen.findAllByText('Required')).toHaveLength(2);
  fireEvent.change(screen.getByLabelText(/document_id/), { target: { value: 'doc_1' } });
  fireEvent.change(screen.getByLabelText(/^page/), { target: { value: '2' } });
  fireEvent.click(screen.getByRole('button', { name: 'Run' }));
  expect(await screen.findByText(/Lab results/)).toBeInTheDocument();
  expect(screen.getByText('succeeded')).toBeInTheDocument();
});
