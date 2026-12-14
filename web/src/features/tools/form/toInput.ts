import type { FormField } from './formFields';

export type FieldValue = string | boolean | Record<string, unknown> | undefined;
export type FormValues = Record<string, FieldValue>;
export type Built = { input: Record<string, unknown>; errors: Record<string, string> };

function parse(field: FormField, value: FieldValue): unknown {
  if (field.kind === 'integer' || field.kind === 'number') {
    const number = Number(value);
    if (Number.isNaN(number) || (field.kind === 'integer' && !Number.isInteger(number))) {
      throw new Error(field.kind === 'integer' ? 'Enter a whole number' : 'Enter a number');
    }
    return number;
  }
  if (field.kind === 'json' && typeof value === 'string') {
    try {
      return JSON.parse(value);
    } catch {
      throw new Error('Enter valid JSON');
    }
  }
  return value;
}

/** The tool input from the form, leaving out empty optional fields; errors per field name. */
export function toInput(fields: FormField[], values: FormValues): Built {
  const built: Built = { input: {}, errors: {} };
  for (const field of fields) {
    const value = values[field.name];
    if (value === undefined || value === '') {
      if (field.required) built.errors[field.name] = 'Required';
      continue;
    }
    try {
      built.input[field.name] = parse(field, value);
    } catch (error) {
      built.errors[field.name] = (error as Error).message;
    }
  }
  return built;
}
