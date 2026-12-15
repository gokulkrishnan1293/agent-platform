import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';
import type { MemoryItem } from '../types';
import { MemoryCard } from './MemoryCard';

afterEach(cleanup);

const item = (patch: Partial<MemoryItem>): MemoryItem => ({
  id: 'mem_01ABCDEFGH',
  scope: { kind: 'playground', agent: 'coder' },
  kind: 'lesson',
  status: 'candidate',
  text: 'For findings with code=I10: reviewers changed page from 3 to 5 in 3 cases.',
  keys: {},
  case_count: 3,
  helped: 0,
  hurt: 0,
  uses: 0,
  provenance: { agent_version: '1.0.0', run_ids: ['run_01XYZ12345'] },
  created_at: '2026-12-14T10:00:00Z',
  updated_at: '2026-12-14T10:00:00Z',
  ...patch,
});

test('a candidate lesson can be approved, retired and edited', () => {
  const review = vi.fn();
  render(
    <MemoryRouter>
      <MemoryCard item={item({})} onReview={review} onEdit={() => undefined} />
    </MemoryRouter>,
  );
  expect(screen.getByText('3 cases')).toBeTruthy();
  fireEvent.click(screen.getByText('Approve'));
  fireEvent.click(screen.getByText('Retire'));
  expect(review.mock.calls).toEqual([['approve'], ['retire']]);
  expect(screen.getByText('Edit')).toBeTruthy();
});

test('episodes are read-only', () => {
  render(
    <MemoryRouter>
      <MemoryCard item={item({ kind: 'episode', status: 'active' })} onReview={vi.fn()} onEdit={vi.fn()} />
    </MemoryRouter>,
  );
  expect(screen.queryByText('Approve')).toBeNull();
  expect(screen.queryByText('Retire')).toBeNull();
  expect(screen.queryByText('Edit')).toBeNull();
});

test('a lesson the agent wrote is marked, and a proposed wording can be adopted', () => {
  const use = vi.fn();
  const proposed = [{ text: 'Read the page map first.', run_id: 'run_2' }];
  const written = item({
    provenance: { agent_version: 'draft', written_by: 'agent' },
    body: { proposed_texts: proposed },
  });
  render(
    <MemoryRouter>
      <MemoryCard item={written} onUseWording={use} />
    </MemoryRouter>,
  );
  expect(screen.getByText('written by the agent')).toBeTruthy();
  fireEvent.click(screen.getByText('Use this wording'));
  expect(use).toHaveBeenCalledWith('Read the page map first.');
});
