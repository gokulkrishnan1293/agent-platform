import { expect, test } from 'vitest';

import { formFields } from './formFields';
import type { JsonSchema } from './jsonSchema';
import { toInput } from './toInput';

// What pydantic emits for split_document and read_page_map inputs.
const split: JsonSchema = {
  type: 'object',
  required: ['document'],
  properties: { document: { $ref: '#/$defs/BlobRef', description: 'The uploaded PDF.' } },
  $defs: {
    BlobRef: {
      type: 'object',
      required: ['blob_id', 'sha256'],
      properties: { blob_id: { type: 'string' }, sha256: { type: 'string' } },
    },
  },
};
const pageMap: JsonSchema = {
  type: 'object',
  required: ['document_id', 'page'],
  properties: {
    term: { anyOf: [{ type: 'string' }, { type: 'null' }], default: null },
    document_id: { type: 'string' },
    page: { type: 'integer', minimum: 1 },
  },
};

test('reads fields from pydantic schemas', () => {
  expect(formFields(split)).toEqual([
    { name: 'document', label: 'document', kind: 'blob', required: true, description: 'The uploaded PDF.' },
  ]);
  const fields = formFields(pageMap);
  expect(fields.map((f) => [f.name, f.kind, f.required])).toEqual([
    ['document_id', 'string', true],
    ['page', 'integer', true],
    ['term', 'string', false],
  ]);
});

test('builds input, skipping empty optional fields and reporting bad ones', () => {
  const fields = formFields(pageMap);
  expect(toInput(fields, { document_id: 'doc_1', page: '3', term: '' })).toEqual({
    input: { document_id: 'doc_1', page: 3 },
    errors: {},
  });
  expect(toInput(fields, { page: '2.5' }).errors).toEqual({
    document_id: 'Required',
    page: 'Enter a whole number',
  });
});
