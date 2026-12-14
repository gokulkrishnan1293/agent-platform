import { expect, test } from 'vitest';

import type { ApplicationDefinition } from '../../lib/contracts';
import { addAgentStep, connect, disconnect, removeStep, renameStep } from './edit';
import { lastSteps, waitsFor } from './order';

const base: ApplicationDefinition = {
  name: 'claims',
  version: 'draft',
  input_schema: {},
  output_schema: {},
  steps: [
    { id: 'read', type: 'agent', agent: { name: 'reader', version: '1.0.0' } },
    {
      id: 'code',
      type: 'agent',
      agent: { name: 'coder', version: '1.0.0' },
      inputs: { pages: '$steps.read.pages' },
    },
    { id: 'note', type: 'tool', tool: { name: 'notes', version: '1' }, after: ['read'] },
  ],
  output: { codes: '$steps.code.findings' },
};

test('an omitted after waits for the previous step; two steps waiting for one run in parallel', () => {
  expect(waitsFor(base.steps)).toEqual({ read: [], code: ['read'], note: ['read'] });
  expect(lastSteps(base.steps)).toEqual(['code', 'note']);
});

test('drawing an edge adds to after, only from an earlier step; removing it takes it out', () => {
  const joined = connect(base, 'code', 'note');
  expect(joined.steps[2]?.after).toEqual(['read', 'code']);
  expect(connect(base, 'note', 'code')).toBe(base);
  expect(disconnect(joined, 'read', 'note').steps[2]?.after).toEqual(['code']);
});

test('removing a step hands its waits to the steps that waited for it', () => {
  const removed = removeStep(base, 'read');
  expect(removed.steps.map((s) => [s.id, s.after])).toEqual([
    ['code', []],
    ['note', []],
  ]);
});

test('renaming a step follows it into after, inputs and the output', () => {
  const renamed = renameStep(base, 'read', 'reader');
  expect(renamed.steps[1]?.inputs).toEqual({ pages: '$steps.reader.pages' });
  expect(renamed.steps[2]?.after).toEqual(['reader']);
  expect(renameStep(base, 'code', 'coding').output).toEqual({ codes: '$steps.coding.findings' });
});

test('an agent from the palette becomes a step pinned at its version, with a unique id', () => {
  const [next, id] = addAgentStep(base, 'sample.read', '2.0.0');
  expect(id).toBe('read_2');
  expect(next.steps.at(-1)).toMatchObject({
    type: 'agent',
    agent: { name: 'sample.read', version: '2.0.0' },
  });
});
