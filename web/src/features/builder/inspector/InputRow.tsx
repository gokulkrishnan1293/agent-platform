import type { JsonSchema } from '../../../lib/contracts';
import { INPUT_CLASS } from '../../../ui';
import type { RefOption } from '../../agents';
import { RefSelect } from './RefSelect';
import { schemaTypes } from './refFit';

type Props = {
  name: string;
  value: unknown;
  schema?: JsonSchema;
  required?: boolean;
  options: RefOption[];
  onChange: (value: unknown) => void;
  onRemove?: () => void;
};

const isRef = (value: unknown) => typeof value === 'string' && value.startsWith('$');

/** One input: a reference picked from what fits, or a literal typed as JSON (plain text is a string). */
export function InputRow({ name, value, schema, required, options, onChange, onRemove }: Props) {
  const literal = value !== undefined && !isRef(value);
  const id = `input-${name}`;
  const types = schemaTypes(schema);
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-baseline gap-2 text-xs">
        <label htmlFor={id} className="font-mono text-sm">
          {name}
        </label>
        <span className="text-muted">
          {types ? [...types].join('|') : 'any'}
          {required ? ', required' : ''}
        </span>
        <select
          aria-label={`${name} source`}
          value={literal ? 'literal' : 'ref'}
          onChange={(e) => onChange(e.target.value === 'literal' ? '' : '$input')}
          className="ml-auto rounded border border-line px-1 text-xs"
        >
          <option value="ref">reference</option>
          <option value="literal">literal</option>
        </select>
        {onRemove && (
          <button
            type="button"
            onClick={onRemove}
            aria-label={`Remove input ${name}`}
            className="text-muted hover:text-danger"
          >
            ×
          </button>
        )}
      </div>
      {literal ? (
        <input
          id={id}
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={typeof value === 'string' ? value : JSON.stringify(value)}
          onChange={(e) => onChange(parseLiteral(e.target.value))}
        />
      ) : (
        <RefSelect
          id={id}
          value={value as string | undefined}
          options={options}
          accepts={types}
          onChange={onChange}
        />
      )}
    </div>
  );
}

function parseLiteral(text: string): unknown {
  try {
    const parsed: unknown = JSON.parse(text);
    return typeof parsed === 'string' && parsed.startsWith('$') ? text : parsed;
  } catch {
    return text;
  }
}
