import { INPUT_CLASS } from '../../../ui';

type Props = {
  id: string;
  value: number | undefined;
  onChange: (value: number | undefined) => void;
  step?: number;
};

/** A number field where blank means "not set" (the default applies). */
export function NumberInput({ id, value, onChange, step = 1 }: Props) {
  return (
    <input
      id={id}
      type="number"
      step={step}
      className={`${INPUT_CLASS} font-mono`}
      value={value ?? ''}
      onChange={(e) => onChange(e.target.value === '' ? undefined : Number(e.target.value))}
    />
  );
}
