import { useState } from 'react';

import type { JsonSchema } from '../../lib/contracts';
import { formFields, toInput, type FormValues } from '../tools';

export type InputFormState = ReturnType<typeof useInputForm>;

/** A run input from a JSON Schema: a field per property, or raw JSON. `input` is null while invalid. */
export function useInputForm(schema: JsonSchema) {
  const fields = formFields(schema);
  const [values, set] = useState<FormValues>(() =>
    Object.fromEntries(fields.filter((f) => f.required && f.kind === 'boolean').map((f) => [f.name, false])),
  );
  const [raw, toggle] = useState(!fields.length);
  const [json, write] = useState('{}');
  const [touched, mark] = useState(false);
  const built = toInput(fields, values);
  let parsed: unknown;
  try {
    parsed = JSON.parse(json);
  } catch {
    parsed = null;
  }
  const valid = raw
    ? !!parsed && typeof parsed === 'object' && !Array.isArray(parsed)
    : !Object.keys(built.errors).length;
  const input = valid ? (raw ? parsed : built.input) : null;
  return { fields, values, set, raw, toggle, json, write, touched, mark, built, valid, input };
}
