import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import type { Application } from '../types';
import { ApplicationList } from './ApplicationList';

afterEach(cleanup);

const app = (name: string, patch: Partial<Application> = {}): Application => ({
  id: 'app_01ABC',
  name,
  description: null,
  status: 'active',
  created_at: '2026-12-14T10:00:00Z',
  agents: [],
  live_version: '0.1.0',
  draft: null,
  ...patch,
});

test('lists applications with what they pin, their status and memory to review', () => {
  const select = vi.fn();
  const link = {
    agent: 'coder',
    pinned_version: '1.2.0',
    version_status: 'published' as const,
    memory_mode: 'on' as const,
    feedback_policy: null,
    linked_at: '',
    updated_at: '',
    to_review: 2,
  };
  render(
    <ApplicationList
      applications={[app('claims', { agents: [link] }), app('audit', { status: 'paused' })]}
      selected="claims"
      onSelect={select}
    />,
  );
  expect(screen.getByText('coder@1.2.0')).toBeTruthy();
  expect(screen.getByText('2 to review')).toBeTruthy();
  expect(screen.getByText('paused')).toBeTruthy();
  expect(screen.getByText('No agents linked')).toBeTruthy();
  fireEvent.click(screen.getByText('audit'));
  expect(select).toHaveBeenCalledWith('audit');
});
