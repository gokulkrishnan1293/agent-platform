import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen, within } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import type { AgentDefinition } from '../../../lib/contracts';
import type { Validation } from '../../agents';
import { Inspector } from './Inspector';

const pageSchema = { type: 'object', required: ['page'], properties: { page: { type: 'integer' } } };
const tool = {
  versions: [{ version: '1.0.0', status: 'active', input_schema: pageSchema }],
  recent_calls: [],
};
const definition: AgentDefinition = {
  name: 'reader',
  version: 'draft',
  input_schema: {},
  output_schema: {},
  model: {},
  steps: [{ id: 'read', type: 'tool', tool: { name: 'read_page', version: '1' }, inputs: {} }],
};
const validation: Validation = {
  problems: [
    {
      severity: 'error',
      code: 'missing_input',
      message: 'the tool needs input page',
      step: 'read',
      field: 'inputs.page',
    },
  ],
  references: {
    read: [
      { ref: '$input.count', type: 'integer' },
      { ref: '$input.title', type: 'string' },
    ],
  },
  outputs: [],
};

afterEach(() => vi.unstubAllGlobals());

test('offers only references whose type fits, and shows the step problems', async () => {
  const respond = (url: string) =>
    Promise.resolve(new Response(JSON.stringify(url.includes('/tools/') ? tool : [])));
  vi.stubGlobal('fetch', vi.fn(respond));
  render(
    <QueryClientProvider client={new QueryClient()}>
      <Inspector
        definition={definition}
        validation={validation}
        selected="read"
        readOnly={false}
        onChange={() => undefined}
        onSelect={() => undefined}
      />
    </QueryClientProvider>,
  );
  expect(screen.getByText(/the tool needs input page/)).toBeInTheDocument();
  const select = await screen.findByLabelText('page');
  const options = within(select)
    .getAllByRole('option')
    .map((o) => o.textContent);
  expect(options.some((o) => o?.startsWith('$input.count'))).toBe(true);
  expect(options.some((o) => o?.startsWith('$input.title'))).toBe(false);
});
