import { expect, test } from 'vitest';

import { fits, labelTypes, schemaTypes } from './refFit';

test('reads types from schemas and labels', () => {
  expect(schemaTypes({ type: 'integer' })).toEqual(new Set(['integer']));
  expect(schemaTypes({ anyOf: [{ type: 'string' }, { type: 'null' }] })).toEqual(new Set(['string', 'null']));
  expect(schemaTypes({})).toBeNull();
  expect(labelTypes('array<object>|null')).toEqual(new Set(['array', 'null']));
});

test('integers fit numbers, strings do not fit integers, unknown fits anything', () => {
  expect(fits('integer', new Set(['number']))).toBe(true);
  expect(fits('string', new Set(['integer']))).toBe(false);
  expect(fits(null, new Set(['integer']))).toBe(true);
  expect(fits('array<object>', null)).toBe(true);
  expect(fits('string|null', new Set(['string']))).toBe(true);
});
