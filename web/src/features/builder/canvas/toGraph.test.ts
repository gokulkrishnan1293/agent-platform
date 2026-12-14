import { expect, test } from 'vitest';

import type { AgentDefinition } from '../../../lib/contracts';
import { toGraph } from './toGraph';

const definition: AgentDefinition = {
  name: 'reader',
  version: 'draft',
  input_schema: {},
  output_schema: {},
  model: {},
  steps: [
    { id: 'split', type: 'tool', tool: { name: 'split_document', version: '1' } },
    {
      id: 'read',
      type: 'agent',
      skill: { name: 'reader.extract', version: 2 },
      tools: [{ name: 'read_page', version: '1' }],
      output_schema: {},
      for_each: '$steps.split.pages',
    },
  ],
};

test('steps sit in a line between the locked steps, with problems on their node', () => {
  const problem = {
    severity: 'error',
    code: 'bad_reference',
    message: 'no step x',
    step: 'read',
    field: 'inputs.page',
  } as const;
  const { nodes, edges } = toGraph(definition, [problem], 'split');
  expect(nodes.map((n) => n.id)).toEqual([
    'load_memory',
    'step:split',
    'step:read',
    'validate_output',
    'write_episode',
  ]);
  expect(edges).toHaveLength(4);
  const read = nodes[2];
  expect(read?.type).toBe('step');
  expect(read?.data).toMatchObject({
    subtitle: 'reader.extract v2',
    chips: ['read_page'],
    forEach: '$steps.split.pages',
    errors: ['inputs.page: no step x'],
  });
  expect(nodes[1]?.data.selected).toBe(true);
});
