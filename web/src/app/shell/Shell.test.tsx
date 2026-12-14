import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { routes } from '../routes';

beforeEach(() => {
  localStorage.clear();
  vi.stubGlobal('fetch', vi.fn().mockReturnValue(new Promise(() => {})));
});

afterEach(cleanup);

function renderAt(path: string) {
  const router = createMemoryRouter(routes, { initialEntries: [path] });
  render(
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
  return router;
}

test('opens on the agents list with the menu collapsed to icons', async () => {
  renderAt('/');
  expect(await screen.findByRole('heading', { name: 'Agents' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Agents' })).toHaveAttribute('aria-current', 'page');
  expect(screen.getByRole('button', { name: 'Expand menu' })).toBeInTheDocument();
  expect(
    within(screen.getByRole('navigation', { name: 'Main' })).queryByText('Observe'),
  ).not.toBeInTheDocument();
});

test('expands the menu and keeps the choice in the browser', async () => {
  renderAt('/runs');
  expect(await screen.findByRole('heading', { name: 'Runs' })).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Expand menu' }));
  expect(within(screen.getByRole('navigation', { name: 'Main' })).getByText('Observe')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Collapse menu' })).toBeInTheDocument();
  expect(localStorage.getItem('agent-platform:menu')).toBe('expanded');
});

test('redirects the old ?app= link to the application page', async () => {
  const router = renderAt('/applications?app=appeal&tab=runs');
  await screen.findByRole('navigation', { name: 'Main' });
  expect(router.state.location.pathname).toBe('/applications/appeal');
  expect(router.state.location.search).toBe('?tab=runs');
});

test('⌘K opens Jump to, which offers the create actions', async () => {
  renderAt('/agents');
  await screen.findByRole('heading', { name: 'Agents' });
  fireEvent.keyDown(window, { key: 'k', metaKey: true });
  const dialog = await screen.findByRole('dialog', { name: 'Jump to' });
  expect(within(dialog).getByText('New agent')).toBeInTheDocument();
});
