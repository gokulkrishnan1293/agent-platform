import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import { ReasoningField } from './ReasoningField';

afterEach(cleanup);

test('an agent picks an effort or turns reasoning off', () => {
  const onChange = vi.fn();
  render(<ReasoningField prefix="agent" value={undefined} step={false} onChange={onChange} />);
  const select = screen.getByLabelText('Reasoning');
  expect(screen.queryByRole('option', { name: "The agent's setting" })).toBeNull();
  fireEvent.change(select, { target: { value: 'medium' } });
  expect(onChange).toHaveBeenLastCalledWith({ effort: 'medium' });
  fireEvent.change(select, { target: { value: 'off' } });
  expect(onChange).toHaveBeenLastCalledWith(undefined);
});

test("a step inherits the agent's setting, or turns it off with null; the budget sits under Advanced", () => {
  const onChange = vi.fn();
  const { rerender } = render(<ReasoningField prefix="step" value={undefined} step onChange={onChange} />);
  expect((screen.getByLabelText('Reasoning') as HTMLSelectElement).value).toBe('inherit');
  fireEvent.change(screen.getByLabelText('Reasoning'), { target: { value: 'off' } });
  expect(onChange).toHaveBeenLastCalledWith(null);
  rerender(<ReasoningField prefix="step" value={{ effort: 'low' }} step onChange={onChange} />);
  fireEvent.change(screen.getByLabelText('Reasoning budget'), { target: { value: '4000' } });
  expect(onChange).toHaveBeenLastCalledWith({ effort: 'low', budget_tokens: 4000 });
  rerender(<ReasoningField prefix="step" value={{ budget_tokens: 4000 }} step onChange={onChange} />);
  expect((screen.getByLabelText('Reasoning') as HTMLSelectElement).value).toBe('budget');
  fireEvent.change(screen.getByLabelText('Reasoning budget'), { target: { value: '' } });
  expect(onChange).toHaveBeenLastCalledWith(null);
});
