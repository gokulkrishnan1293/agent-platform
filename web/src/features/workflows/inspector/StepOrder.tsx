import type { WorkflowStep } from '../../../lib/contracts';
import { Field } from '../../../ui';
import type { RefOption } from '../../agents';
import { RefSelect } from '../../builder/inspector/RefSelect';
import { earlier, waitsFor } from '../order';

type Props = {
  step: WorkflowStep;
  steps: WorkflowStep[];
  options: RefOption[];
  readOnly: boolean;
  onChange: (step: WorkflowStep) => void;
};

/** What the step waits for (earlier steps only; none: it starts with the run), and what it runs once per. */
export function StepOrder({ step, steps, options, readOnly, onChange }: Props) {
  const waits = waitsFor(steps)[step.id] ?? [];
  const toggle = (id: string) =>
    onChange({ ...step, after: waits.includes(id) ? waits.filter((w) => w !== id) : [...waits, id] });
  const candidates = earlier(steps, step.id);
  return (
    <div className="flex flex-col gap-3">
      <fieldset className="flex flex-col gap-1">
        <legend className="text-xs font-medium tracking-wide text-muted uppercase">Waits for</legend>
        {candidates.length === 0 && <p className="text-xs text-muted">The first step starts with the run.</p>}
        {candidates.map((id) => (
          <label key={id} className="flex items-center gap-2 font-mono text-xs">
            <input
              type="checkbox"
              disabled={readOnly}
              checked={waits.includes(id)}
              onChange={() => toggle(id)}
            />
            {id}
          </label>
        ))}
        {candidates.length > 0 && waits.length === 0 && (
          <p className="text-xs text-muted">
            Nothing checked: starts with the run, alongside other such steps.
          </p>
        )}
      </fieldset>
      <Field label="For each" htmlFor="step-for-each" hint="Runs the step once per element, in parallel.">
        <RefSelect
          id="step-for-each"
          value={step.for_each}
          options={options}
          accepts={new Set(['array'])}
          empty="— once"
          onChange={(ref) => onChange({ ...step, for_each: ref })}
        />
      </Field>
    </div>
  );
}
