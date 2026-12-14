import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { beforeEach, expect, test, vi } from 'vitest';

import { routes } from '../routes';

beforeEach(() => vi.stubGlobal('fetch', vi.fn().mockReturnValue(new Promise(() => {}))));

function renderAt(path: string) {
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

test('opens Agent Studio on the agents list', async () => {
  renderAt('/');
  expect(await screen.findByRole('heading', { name: 'Agent Studio' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Agent Studio' })).toHaveAttribute('aria-current', 'page');
  expect(screen.getByRole('link', { name: 'Agents' })).toHaveClass('bg-ink');
});

test('switches to Application Studio for runs', async () => {
  renderAt('/runs');
  expect(await screen.findByRole('heading', { name: 'Application Studio' })).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: 'Run history' })).toBeInTheDocument();
});
