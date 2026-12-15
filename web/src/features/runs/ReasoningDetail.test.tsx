import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test } from 'vitest';
import { ReasoningDetail } from './ReasoningDetail';

afterEach(cleanup);

test('shows the summary, then the full reasoning on demand', () => {
  const data = { reasoning_tokens: 40, reasoning_summary: 'short', reasoning: 'short and the rest' };
  render(<ReasoningDetail data={data} loading={false} />);
  expect(screen.getByText('Reasoning · 40 tokens')).toBeTruthy();
  fireEvent.click(screen.getByRole('button', { name: 'Show full reasoning' }));
  expect(screen.getByText('short and the rest')).toBeTruthy();
});

test('says when the provider returned no text or withheld some, and is absent without reasoning', () => {
  const { rerender, container } = render(
    <ReasoningDetail data={{ reasoning_tokens: 12, reasoning_redacted: true }} loading={false} />,
  );
  expect(screen.getByText(/returned no reasoning text/)).toBeTruthy();
  expect(screen.getByText(/withheld some/)).toBeTruthy();
  rerender(<ReasoningDetail data={{ decision_summary: 'x' }} loading={false} />);
  expect(container.innerHTML).toBe('');
});
