import { Play } from 'lucide-react';
import { useState } from 'react';
import type { AgentDefinition } from '../../lib/contracts';
import { Button, INPUT_CLASS } from '../../ui';
import { FieldInput, formFields, toInput, type FormValues } from '../tools';

type Props = {
  definition: AgentDefinition;
  submit: (input: unknown, memory: string) => void;
  disabled: boolean;
};

export function Inputs({ definition, submit, disabled }: Props) {
  const fields = formFields(definition.input_schema);
  const [values, set] = useState<FormValues>(() =>
    Object.fromEntries(fields.filter((f) => f.required && f.kind === 'boolean').map((f) => [f.name, false])),
  );
  const [raw, toggle] = useState(!fields.length);
  const [json, write] = useState('{}');
  const [memory, mode] = useState('off');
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
  return (
    <form
      className="space-y-5 rounded-2xl border border-line bg-surface p-5 shadow-sm"
      onSubmit={(e) => {
        e.preventDefault();
        mark(true);
        if (valid) submit(raw ? parsed : built.input, memory);
      }}
    >
      <div className="flex items-center justify-between">
        <h3 className="font-semibold">Run inputs</h3>
        {!!fields.length && (
          <Button
            onClick={() => {
              if (!raw) write(JSON.stringify(built.input, null, 2));
              toggle(!raw);
              mark(false);
            }}
          >
            {raw ? 'Use fields' : 'Use JSON'}
          </Button>
        )}
      </div>
      {raw ? (
        <>
          <textarea
            aria-label="Run input JSON"
            className={INPUT_CLASS + ' font-mono text-xs'}
            rows={10}
            value={json}
            onChange={(e) => write(e.target.value)}
          />
          {!valid && (
            <p role="alert" className="text-xs text-danger">
              Enter a JSON object.
            </p>
          )}
        </>
      ) : (
        fields.map((field) => (
          <FieldInput
            key={field.name}
            field={{ ...field, label: (field.name in built.input ? '✓ ' : '') + field.name }}
            value={values[field.name]}
            error={touched ? built.errors[field.name] : undefined}
            onChange={(value) => set((prev) => ({ ...prev, [field.name]: value }))}
          />
        ))
      )}
      <label className="block space-y-1 text-xs text-muted">
        Memory mode
        <select className={INPUT_CLASS} value={memory} onChange={(e) => mode(e.target.value)}>
          {['off', 'on', 'frozen'].map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
      </label>
      {memory !== 'off' && (
        <p className="text-xs text-warn">Mode recorded only. Memory is not available yet.</p>
      )}
      <Button className="w-full py-3" variant="primary" type="submit" disabled={disabled}>
        <Play aria-hidden size={16} /> Run agent
      </Button>
      <p className="text-xs leading-relaxed text-muted">
        Playground runs are separate from application metrics.
      </p>
    </form>
  );
}
