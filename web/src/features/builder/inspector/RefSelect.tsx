import type { RefOption } from '../../agents';
import { INPUT_CLASS } from '../../../ui';
import { fits } from './refFit';

type Props = {
  id: string;
  value: string | undefined;
  options: RefOption[];
  accepts: Set<string> | null;
  onChange: (ref: string | undefined) => void;
  empty?: string;
};

/** References whose type fits, with the type shown; a current value that doesn't fit stays visible. */
export function RefSelect({ id, value, options, accepts, onChange, empty = '—' }: Props) {
  const fitting = options.filter((option) => fits(option.type, accepts));
  const current = value && !fitting.some((o) => o.ref === value) ? value : undefined;
  return (
    <select
      id={id}
      value={value ?? ''}
      onChange={(e) => onChange(e.target.value || undefined)}
      className={`${INPUT_CLASS} font-mono text-xs`}
    >
      <option value="">{empty}</option>
      {current && <option value={current}>{current} (doesn't fit or no longer exists)</option>}
      {fitting.map((option) => (
        <option key={option.ref} value={option.ref}>
          {option.ref}
          {option.type ? `  ·  ${option.type}` : ''}
        </option>
      ))}
    </select>
  );
}
