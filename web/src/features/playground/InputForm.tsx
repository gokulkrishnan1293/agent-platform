import { Button, INPUT_CLASS } from '../../ui';
import { FieldInput } from '../tools';
import type { InputFormState } from './useInputForm';

/** The fields (or the JSON box) of `useInputForm`, under a title with the fields/JSON switch. */
export function InputForm({ form, title }: { form: InputFormState; title: string }) {
  const { fields, values, set, raw, toggle, json, write, touched, mark, built, valid } = form;
  return (
    <>
      <div className="flex items-center justify-between">
        <h3 className="font-semibold">{title}</h3>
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
    </>
  );
}
