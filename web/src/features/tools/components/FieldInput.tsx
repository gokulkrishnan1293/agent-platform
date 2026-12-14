import type { FormField } from '../form/formFields';
import type { FieldValue } from '../form/toInput';
import { BlobField } from './BlobField';

type Props = { field: FormField; value: FieldValue; error?: string; onChange: (value: FieldValue) => void };

const INPUT = 'w-full rounded-md border border-line bg-surface px-2.5 py-1.5 text-sm';

function Control({ field, value, onChange }: Props) {
  const id = `field-${field.name}`;
  const text = typeof value === 'string' ? value : '';
  switch (field.kind) {
    case 'blob':
      return <BlobField id={id} value={value} onChange={onChange} />;
    case 'boolean':
      return (
        <input
          id={id}
          type="checkbox"
          checked={value === true}
          onChange={(e) => onChange(e.target.checked)}
        />
      );
    case 'enum':
      return (
        <select id={id} className={INPUT} value={text} onChange={(e) => onChange(e.target.value)}>
          <option value="">—</option>
          {field.options?.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </select>
      );
    case 'json':
      return (
        <textarea
          id={id}
          rows={4}
          className={`${INPUT} font-mono`}
          value={text}
          onChange={(e) => onChange(e.target.value)}
        />
      );
    default: {
      const numeric = field.kind === 'integer' || field.kind === 'number';
      const extra = numeric ? { inputMode: 'decimal' as const, min: field.minimum } : {};
      return (
        <input
          id={id}
          className={`${INPUT} font-mono`}
          value={text}
          onChange={(e) => onChange(e.target.value)}
          {...extra}
        />
      );
    }
  }
}

/** One labelled input for a schema field, with its description and validation message. */
export function FieldInput(props: Props) {
  const { field, error } = props;
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={`field-${field.name}`} className="flex items-baseline gap-2 text-sm">
        <span className="font-mono">{field.label}</span>
        <span className="text-xs text-muted">
          {field.kind}
          {field.required ? ', required' : ''}
        </span>
      </label>
      <Control {...props} />
      {field.description && <p className="text-xs text-muted">{field.description}</p>}
      {error && <p className="text-xs text-danger">{error}</p>}
    </div>
  );
}
