import { expect, test } from 'vitest';
import type { AgentDefinition } from '../../../lib/contracts';
import { policyTemplate } from './policyTemplate';

test('a new policy starts from the version’s item collections and charges misses to the last step', () => {
  const definition = {
    name: 'coder',
    input_schema: {},
    output_schema: {
      'x-item-collections': {
        findings: { path: 'findings', label: 'code' },
        notes: { path: 'notes', match: ['id'], compare: { text: 'normalised' } },
      },
    },
    steps: [{ id: 'classify' }],
  } as unknown as AgentDefinition;
  expect(policyTemplate(definition)).toEqual({
    key: 'case_key',
    window_days: 30,
    partial: false,
    collections: {
      findings: { match: ['code'], producer_step: 'classify' },
      notes: { match: ['id'], compare: { text: 'normalised' }, producer_step: 'classify' },
    },
  });
});
