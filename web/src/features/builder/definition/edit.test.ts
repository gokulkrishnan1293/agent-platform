import { expect, test } from 'vitest';

import type { AgentDefinition } from '../../../lib/contracts';
import { addAgentStep, addToolStep, moveStep, removeStep, setInput, uniqueId } from './edit';

const empty: AgentDefinition = {
  name: 'reader',
  version: 'draft',
  input_schema: {},
  output_schema: {},
  model: {},
  steps: [],
};

test('adds steps with unique ids on the major tool version', () => {
  const [one, first] = addToolStep(empty, 'read_page', '1.2.0');
  const [two, second] = addToolStep(one, 'read_page', '1.2.0');
  expect([first, second]).toEqual(['read_page', 'read_page_2']);
  expect(two.steps[0]).toMatchObject({ type: 'tool', tool: { name: 'read_page', version: '1' } });
  const [three, agent] = addAgentStep(two);
  expect(three.steps.at(-1)).toMatchObject({ id: agent, type: 'agent' });
  expect(uniqueId(three, 'Read Pages!')).toBe('read_pages_');
});

test('moves, removes and maps inputs', () => {
  const [one] = addToolStep(empty, 'split_document', '1.0.0');
  const [two] = addAgentStep(one);
  const moved = moveStep(two, 'agent_step', -1);
  expect(moved.steps.map((s) => s.id)).toEqual(['agent_step', 'split_document']);
  expect(moveStep(moved, 'agent_step', -1)).toBe(moved);
  expect(removeStep(moved, 'agent_step').steps).toHaveLength(1);
  const [first] = two.steps;
  if (!first) throw new Error('expected a step');
  const step = setInput(first, 'document', '$input.document');
  expect(step.inputs).toEqual({ document: '$input.document' });
  expect(setInput(step, 'document', undefined).inputs).toEqual({});
});
