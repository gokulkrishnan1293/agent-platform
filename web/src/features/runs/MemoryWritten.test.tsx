import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, test } from 'vitest';
import { MemoryWritten } from './MemoryWritten';

afterEach(cleanup);

test('a remember call shows its text, result, reason and match', () => {
  render(
    <MemoryWritten
      data={{
        scope: 'playground/coder',
        source: 'remember',
        text: 'Lesson about pages.',
        result: 'already_known',
        reason: 'given_to_this_run',
        matched_by: 'similar',
        similarity: 0.71,
        items: [{ memory_id: 'mem_01ABC', kind: 'lesson' }],
      }}
    />,
  );
  expect(screen.getByText('Lesson about pages.')).toBeTruthy();
  expect(screen.getByText('already known')).toBeTruthy();
  expect(screen.getByText(/cannot confirm it/)).toBeTruthy();
  expect(screen.getByText(/matched by similar \(0.71\)/)).toBeTruthy();
  expect(screen.getByText('lesson mem_01ABC')).toBeTruthy();
});
