import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { DeleteDialog } from './DeleteDialog';

afterEach(cleanup);

const props = { kind: 'agent' as const, name: 'reader', pending: false, error: null, onClose: () => {} };

test('deletes only once the name is typed', () => {
  const onDelete = vi.fn();
  render(<DeleteDialog {...props} blockedBy={null} onDelete={onDelete} />);
  const button = screen.getByRole('button', { name: 'Delete agent' }) as HTMLButtonElement;
  expect(button.disabled).toBe(true);
  fireEvent.change(screen.getByLabelText('Type reader to confirm'), { target: { value: 'reader' } });
  fireEvent.click(button);
  expect(onDelete).toHaveBeenCalledOnce();
});

test('lists the applications that block the delete and offers none', () => {
  render(<DeleteDialog {...props} blockedBy={['claims']} onDelete={vi.fn()} />);
  expect(screen.getByText('claims')).toBeTruthy();
  expect(screen.queryByRole('button', { name: 'Delete agent' })).toBeNull();
});
