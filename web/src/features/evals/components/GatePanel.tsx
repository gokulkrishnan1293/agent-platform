import type { AgentDefinition } from '../../../lib/contracts';
import { Field, INPUT_CLASS } from '../../../ui';
import { useGate } from '../hooks/useEvals';
import type { EvalSet } from '../types';
import { GateStatus } from './GateStatus';

type Gate = { eval_set: string; min?: Record<string, number>; no_worse_than_published?: boolean };
type Props = {
  agent: string;
  sets: EvalSet[];
  definition: AgentDefinition;
  onChange?: (change: (current: AgentDefinition) => AgentDefinition) => void;
};

const toText = (min: Record<string, number> = {}) =>
  Object.entries(min)
    .map(([k, v]) => `${k}: ${v}`)
    .join('\n');
const fromText = (text: string) =>
  Object.fromEntries(
    text
      .split('\n')
      .map((line) => line.split(':').map((p) => p.trim()))
      .filter(([k, v]) => k && v && !isNaN(Number(v)))
      .map(([k, v]) => [k, Number(v)]),
  );

/** The draft's eval gate (saved with the draft) and whether the latest eval run meets it. */
export function GatePanel({ agent, sets, definition, onChange }: Props) {
  const gateCheck = useGate(agent);
  const gate = definition.eval_gate as Gate | undefined;
  const set = (next: Gate | undefined) => {
    onChange?.((current) => {
      const rest = { ...current };
      delete rest.eval_gate;
      return next ? { ...rest, eval_gate: next } : rest;
    });
  };
  return (
    <div className="flex flex-col gap-4">
      {gateCheck.data && <GateStatus gate={gateCheck.data} />}
      <Field
        label="Gate eval set"
        htmlFor="gate-set"
        hint="Publishing needs an eval run of this exact draft that meets the gate."
      >
        <select
          id="gate-set"
          className={INPUT_CLASS}
          disabled={!onChange}
          value={gate?.eval_set ?? ''}
          onChange={(e) => set(e.target.value ? { ...gate, eval_set: e.target.value } : undefined)}
        >
          <option value="">No gate (publishing asks for confirmation)</option>
          {sets.map((s) => (
            <option key={s.id}>{s.name}</option>
          ))}
        </select>
      </Field>
      {gate && (
        <>
          <Field
            label="Minimums"
            htmlFor="gate-min"
            hint="One `metric: value` per line, e.g. f1.findings: 0.85. None means score only."
          >
            <textarea
              id="gate-min"
              rows={4}
              disabled={!onChange}
              className={`${INPUT_CLASS} font-mono text-xs`}
              defaultValue={toText(gate.min)}
              onBlur={(e) => set({ ...gate, min: fromText(e.target.value) })}
            />
          </Field>
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              disabled={!onChange}
              checked={gate.no_worse_than_published ?? true}
              onChange={(e) => set({ ...gate, no_worse_than_published: e.target.checked })}
            />
            No worse than the latest published version on the same set
          </label>
        </>
      )}
    </div>
  );
}
