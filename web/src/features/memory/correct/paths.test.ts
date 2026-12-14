import { expect, test } from 'vitest';
import { coerce, itemsAt, withItems } from './paths';

test('items at a nested path are read and replaced without touching the rest', () => {
  const output = { result: { findings: [{ code: 'A' }] }, summary: 'x' };
  expect(itemsAt(output, 'result.findings')).toEqual([{ code: 'A' }]);
  expect(itemsAt(output, 'missing')).toEqual([]);
  expect(withItems(output, 'result.findings', [])).toEqual({ result: { findings: [] }, summary: 'x' });
});

test('edited text keeps the field type', () => {
  expect(coerce(3, '5')).toBe(5);
  expect(coerce(3, 'five')).toBe('five');
  expect(coerce(false, 'true')).toBe(true);
  expect(coerce({ a: 1 }, '{"a":2}')).toEqual({ a: 2 });
  expect(coerce('x', '7')).toBe('7');
});
