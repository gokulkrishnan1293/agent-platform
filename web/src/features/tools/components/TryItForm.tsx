import { type FormEvent, useMemo, useState } from 'react';

import { Button } from '../../../ui';
import type { ToolVersion } from '../api';
import { formFields } from '../form/formFields';
import { type FieldValue, type FormValues, toInput } from '../form/toInput';
import { useTryTool } from '../hooks/useTryTool';
import { FieldInput } from './FieldInput';
import { TryResult } from './TryResult';

/** A form generated from the input schema; submits a tool_test run and shows its result. */
export function TryItForm({ name, version }: { name: string; version: ToolVersion }) {
  const fields = useMemo(() => formFields(version.input_schema), [version.input_schema]);
  const [values, setValues] = useState<FormValues>({});
  const [errors, setErrors] = useState<Record<string, string>>({});
  const run = useTryTool();
  const set = (field: string) => (value: FieldValue) => setValues((prev) => ({ ...prev, [field]: value }));

  const submit = (event: FormEvent) => {
    event.preventDefault();
    const built = toInput(fields, values);
    setErrors(built.errors);
    if (Object.keys(built.errors).length === 0) {
      run.mutate({ name, version: version.version, input: built.input });
    }
  };

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-4">
      {fields.length === 0 && <p className="text-sm text-muted">This tool takes no input.</p>}
      {fields.map((field) => (
        <FieldInput
          key={field.name}
          field={field}
          value={values[field.name]}
          error={errors[field.name]}
          onChange={set(field.name)}
        />
      ))}
      <div>
        <Button type="submit" variant="primary" disabled={run.isPending || version.status === 'missing'}>
          {run.isPending ? 'Running…' : 'Run'}
        </Button>
      </div>
      {run.isError && <p className="text-sm text-danger">{run.error.message}</p>}
      {run.data && <TryResult result={run.data} />}
    </form>
  );
}
