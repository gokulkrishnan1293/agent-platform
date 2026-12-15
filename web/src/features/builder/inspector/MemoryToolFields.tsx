import type { MemoryPolicy, RecallTool, RememberTool } from '../../../lib/contracts';
import { Field } from '../../../ui';
import { NumberInput } from './NumberInput';

type Props = { value: MemoryPolicy; set: (patch: Partial<MemoryPolicy>) => void };

type Numbers<T> = readonly (readonly [keyof T & string, string, number, number?])[];
const RECALL: Numbers<RecallTool> = [
  ['max_calls', 'Searches per step', 3],
  ['max_items', 'Items per search', 5],
];
const REMEMBER: Numbers<RememberTool> = [
  ['max_writes', 'Writes per step', 2],
  ['activate_after', 'Activate after cases (0: review only)', 3],
  ['similarity', 'Same lesson at similarity', 0.6, 0.05],
];

/** The memory tools: search memory and write lessons during a task (docs/06-memory.md#memory-tools-during-a-task). */
export function MemoryToolFields({ value, set }: Props) {
  const recall = value.recall_tool ?? {};
  const remember = value.remember_tool ?? {};
  const setRecall = (patch: Partial<RecallTool>) => set({ recall_tool: { ...recall, ...patch } });
  const setRemember = (patch: Partial<RememberTool>) => set({ remember_tool: { ...remember, ...patch } });
  const check = (id: string, label: string, checked: boolean, change: (on: boolean) => void) => (
    <label htmlFor={id} className="flex items-center gap-2 text-sm">
      <input id={id} type="checkbox" checked={checked} onChange={(e) => change(e.target.checked)} />
      {label}
    </label>
  );
  return (
    <div className="flex flex-col gap-2 border-t border-line-2 pt-3">
      {check('memory-recall', 'Search memory during a task', !!recall.enabled, (on) =>
        setRecall({ enabled: on }),
      )}
      {recall.enabled && (
        <div className="grid grid-cols-2 gap-2 pl-6">
          {RECALL.map(([key, label, fallback]) => (
            <Field key={key} label={label} htmlFor={'memory-recall-' + key} hint={`Default ${fallback}`}>
              <NumberInput
                id={'memory-recall-' + key}
                value={recall[key] as number | undefined}
                onChange={(n) => setRecall({ [key]: n })}
              />
            </Field>
          ))}
          {check('memory-candidates', 'Include unverified lessons', !!recall.include_candidates, (on) =>
            setRecall({ include_candidates: on }),
          )}
        </div>
      )}
      {check('memory-remember', 'Write lessons during a task', !!remember.enabled, (on) =>
        setRemember({ enabled: on }),
      )}
      {remember.enabled && (
        <div className="grid grid-cols-3 gap-2 pl-6">
          {REMEMBER.map(([key, label, fallback, step]) => (
            <Field key={key} label={label} htmlFor={'memory-remember-' + key} hint={`Default ${fallback}`}>
              <NumberInput
                id={'memory-remember-' + key}
                step={step}
                value={remember[key] as number | undefined}
                onChange={(n) => setRemember({ [key]: n })}
              />
            </Field>
          ))}
        </div>
      )}
    </div>
  );
}
