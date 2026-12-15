import type { MemoryPolicy } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import { MemoryToolFields } from './MemoryToolFields';
import { NumberInput } from './NumberInput';

type Props = { value: MemoryPolicy | undefined; onChange: (memory: MemoryPolicy) => void };

const lines = (keys: Record<string, string> = {}) =>
  Object.entries(keys)
    .map(([k, v]) => `${k}=${v}`)
    .join('\n');
const parse = (text: string) =>
  Object.fromEntries(
    text
      .split('\n')
      .map((line) => line.split('=').map((part) => part.trim()))
      .filter(([k, v]) => k && v),
  ) as Record<string, string>;

/** The agent's memory policy: task keys, search terms, recall size, episodes, promotion, tools (docs/06). */
export function MemoryFields({ value = {}, onChange }: Props) {
  const set = (patch: Partial<MemoryPolicy>) => onChange({ ...value, ...patch });
  const numbers = [
    ['max_items', 'Items per run', 8],
    ['promote_after', 'Promote after cases', 3],
    ['demote_margin', 'Demote when hurt − helped ≥', 2],
  ] as const;
  return (
    <fieldset className="flex flex-col gap-3 rounded-lg border border-line-2 p-3">
      <legend className="px-1 text-xs font-medium tracking-wide text-muted uppercase">Memory</legend>
      <Field label="Task keys" htmlFor="memory-keys" hint="One per line: name=$input.field. Filters recall.">
        <textarea
          id="memory-keys"
          rows={2}
          className={`${INPUT_CLASS} font-mono text-xs`}
          defaultValue={lines(value.keys)}
          onBlur={(e) => set({ keys: parse(e.target.value) })}
        />
      </Field>
      <Field label="Search from" htmlFor="memory-search" hint="Comma-separated references, e.g. $input.codes">
        <input
          id="memory-search"
          className={`${INPUT_CLASS} font-mono text-xs`}
          defaultValue={(value.search_from ?? []).join(', ')}
          onBlur={(e) =>
            set({
              search_from: e.target.value
                .split(',')
                .map((s) => s.trim())
                .filter(Boolean),
            })
          }
        />
      </Field>
      <div className="grid grid-cols-3 gap-2">
        {numbers.map(([key, label, fallback]) => (
          <Field key={key} label={label} htmlFor={'memory-' + key} hint={`Default ${fallback}`}>
            <NumberInput id={'memory-' + key} value={value[key]} onChange={(n) => set({ [key]: n })} />
          </Field>
        ))}
      </div>
      {(
        [
          ['write_episodes', 'Write an episode after each run', true],
          ['auto_activate', 'Activate promoted lessons without review', false],
        ] as const
      ).map(([key, label, fallback]) => (
        <label key={key} className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={value[key] ?? fallback}
            onChange={(e) => set({ [key]: e.target.checked })}
          />
          {label}
        </label>
      ))}
      <MemoryToolFields value={value} set={set} />
    </fieldset>
  );
}
