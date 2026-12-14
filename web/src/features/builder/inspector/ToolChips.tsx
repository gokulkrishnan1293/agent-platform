import type { ToolRef } from '../../../lib/contracts';
import { INPUT_CLASS } from '../../../ui';
import { useTools } from '../../tools';

type Props = { value: ToolRef[]; onChange: (tools: ToolRef[]) => void };

/** The tools an agent step's model may call, as chips; added on their major version. */
export function ToolChips({ value, onChange }: Props) {
  const tools = useTools();
  const available = (tools.data ?? []).filter(
    (t) => t.status !== 'missing' && !value.some((v) => v.name === t.name),
  );
  return (
    <div className="flex flex-col gap-2">
      <ul className="flex flex-wrap gap-1.5">
        {value.length === 0 && (
          <li className="text-xs text-muted">No tools: the model only reads its inputs.</li>
        )}
        {value.map((ref) => (
          <li
            key={ref.name}
            className="flex items-center gap-1 rounded-full bg-link-soft px-2 py-0.5 font-mono text-xs text-link-ink"
          >
            {ref.name}@{ref.version}
            <button
              type="button"
              aria-label={`Remove ${ref.name}`}
              onClick={() => onChange(value.filter((v) => v !== ref))}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
      <select
        aria-label="Allow a tool"
        className={`${INPUT_CLASS} text-xs`}
        value=""
        onChange={(e) => {
          const tool = available.find((t) => t.name === e.target.value);
          if (tool)
            onChange([...value, { name: tool.name, version: tool.latest_version.split('.')[0] ?? '1' }]);
        }}
      >
        <option value="">Allow a tool…</option>
        {available.map((t) => (
          <option key={t.name} value={t.name}>
            {t.name}
            {t.metrics.degraded ? ' (degraded)' : ''}
          </option>
        ))}
      </select>
    </div>
  );
}
