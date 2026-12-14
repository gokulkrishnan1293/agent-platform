import { expect, test } from 'vitest';

import type { ApplicationDefinition } from '../../../lib/contracts';
import { stepChanges } from './stepChanges';

const live: ApplicationDefinition = {
  name: 'appeal',
  version: '0.1.0',
  input_schema: {},
  output_schema: {},
  steps: [
    { id: 'read', type: 'agent', agent: { name: 'reader', version: '1.0.0' }, after: [] },
    { id: 'services', type: 'agent', agent: { name: 'service', version: '0.3.0' }, after: ['read'] },
    {
      id: 'meds',
      type: 'agent',
      agent: { name: 'mar', version: '0.2.0' },
      after: ['read'],
      memory_mode: 'off',
    },
  ],
};

test('names what each step changed, what was added and removed; unchanged steps are left out', () => {
  const draft: ApplicationDefinition = {
    ...live,
    steps: [
      ...live.steps.slice(0, 1),
      { id: 'services', type: 'agent', agent: { name: 'service', version: '0.4.0' }, after: ['read'] },
      {
        id: 'meds',
        type: 'agent',
        agent: { name: 'mar', version: '0.2.0' },
        after: ['read'],
        memory_mode: 'on',
      },
      { id: 'split', type: 'tool', tool: { name: 'split_document', version: '1.0.0' }, after: ['read'] },
    ],
    output: '$steps.services',
  };
  expect(stepChanges(draft, live)).toEqual([
    { step: 'services', kind: 'changed', message: 'service@0.3.0 → service@0.4.0' },
    { step: 'meds', kind: 'changed', message: 'memory off → on' },
    { step: 'split', kind: 'added', message: 'added: runs split_document@1.0.0' },
    { step: null, kind: 'changed', message: 'output mapping' },
  ]);
  const removed = stepChanges({ ...live, steps: live.steps.slice(0, 2) }, live);
  expect(removed).toEqual([{ step: null, kind: 'removed', message: 'step meds removed (ran mar@0.2.0)' }]);
  expect(stepChanges(live, live)).toEqual([]);
});
