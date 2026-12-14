import { INPUT_CLASS } from '../../../ui';

type Props = {
  label: string;
  value: string;
  options: string[];
  onChange: (value: string) => void;
  names?: Record<string, string>;
};

/** A labelled select; an empty option reads `all` unless `names` says otherwise. */
export function Choice({ label, value, options, onChange, names = {} }: Props) {
  return (
    <label className="space-y-1 text-xs text-muted">
      {label}
      <select className={INPUT_CLASS} value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => (
          <option key={o} value={o}>
            {names[o] ?? (o || 'all')}
          </option>
        ))}
      </select>
    </label>
  );
}
