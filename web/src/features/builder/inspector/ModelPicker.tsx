import { INPUT_CLASS } from '../../../ui';
import { useModels } from '../../agents';

type Props = {
  id: string;
  value: string | undefined;
  onChange: (name: string | undefined) => void;
  inherit?: string;
};

/** Models exactly as the proxy lists them; free text with a warning when there is no list. */
export function ModelPicker({ id, value, onChange, inherit }: Props) {
  const models = useModels();
  const list = models.data;
  if (list && !list.available) {
    return (
      <div className="flex flex-col gap-1">
        <input
          id={id}
          className={`${INPUT_CLASS} font-mono text-xs`}
          placeholder={inherit ? `inherit (${inherit})` : 'model id as the proxy lists it'}
          value={value ?? ''}
          onChange={(e) => onChange(e.target.value || undefined)}
        />
        <p className="text-xs text-warn-ink">No model list: {list.reason}</p>
      </div>
    );
  }
  const known = list?.models ?? [];
  return (
    <select
      id={id}
      className={`${INPUT_CLASS} font-mono text-xs`}
      value={value ?? ''}
      onChange={(e) => onChange(e.target.value || undefined)}
    >
      <option value="">{inherit !== undefined ? `inherit (${inherit || 'none'})` : 'Pick a model…'}</option>
      {value && !known.includes(value) && <option value={value}>{value} (not listed by the proxy)</option>}
      {known.map((name) => (
        <option key={name} value={name}>
          {name}
        </option>
      ))}
    </select>
  );
}
