import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { RenameDialog } from './RenameDialog';

afterEach(cleanup);

const props = { name: 'claims', note: 'History stays.', pending: false, error: null, onClose: () => {} };

test('renames to a valid name only', () => {
  const onRename = vi.fn();
  render(<RenameDialog {...props} onRename={onRename} />);
  const input = screen.getByLabelText('New name');
  const button = screen.getByRole('button', { name: 'Rename' }) as HTMLButtonElement;
  fireEvent.change(input, { target: { value: 'Bad Name' } });
  expect(button.disabled).toBe(true);
  fireEvent.change(input, { target: { value: 'claims_v2' } });
  fireEvent.click(button);
  expect(onRename).toHaveBeenCalledWith('claims_v2');
});

test('shows the note and the refusal', () => {
  render(<RenameDialog {...props} error="an application named audit exists" onRename={vi.fn()} />);
  expect(screen.getByText('History stays.')).toBeTruthy();
  expect(screen.getByText('an application named audit exists')).toBeTruthy();
});
