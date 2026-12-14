import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { CopyDialog } from './CopyDialog';

afterEach(cleanup);

const props = {
  kind: 'agent' as const,
  source: 'reader',
  description: 'Reads pages.',
  startsFrom: 'version 1.2.0',
  notCopied: 'memory',
  pending: false,
  error: null,
  onClose: () => {},
};

test('prefills the name and description and says where the copy starts', () => {
  const onCopy = vi.fn();
  render(<CopyDialog {...props} onCopy={onCopy} />);
  expect(screen.getByText(/starts from reader's version 1\.2\.0/)).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Copy agent' }));
  expect(onCopy).toHaveBeenCalledWith('reader_copy', 'Reads pages.');
});

test('refuses a name that is not a slug', () => {
  const onCopy = vi.fn();
  render(<CopyDialog {...props} onCopy={onCopy} />);
  fireEvent.change(screen.getByLabelText('New name'), { target: { value: 'Bad Name' } });
  fireEvent.click(screen.getByRole('button', { name: 'Copy agent' }));
  expect(onCopy).not.toHaveBeenCalled();
  expect(screen.getByText(/Lowercase letters/)).toBeTruthy();
});
