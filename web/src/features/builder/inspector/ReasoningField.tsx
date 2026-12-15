import type { Reasoning } from '../../../lib/contracts';
import { Disclosure, Field, INPUT_CLASS } from '../../../ui';
import { NumberInput } from './NumberInput';

type Value = Reasoning | null | undefined;
type Props = { prefix: string; value: Value; onChange: (value: Value) => void; step: boolean };

const EFFORTS = ['low', 'medium', 'high'] as const;

function choice(value: Value, step: boolean): string {
  if (value === undefined) return step ? 'inherit' : 'off';
  if (value === null) return 'off';
  return value.effort ?? 'budget';
}

/** Reasoning (docs/03-agents.md#reasoning): effort first; a token budget under Advanced. */
export function ReasoningField({ prefix, value, onChange, step }: Props) {
  const current = choice(value, step);
  const pick = (next: string) => {
    if (next === 'inherit') onChange(undefined);
    else if (next === 'off') onChange(step ? null : undefined);
    else if (next !== 'budget') onChange({ ...(value ?? {}), effort: next as Reasoning['effort'] });
  };
  const budget = (tokens: number | undefined) => {
    const next: Reasoning = { ...(value ?? {}), budget_tokens: tokens };
    if (tokens === undefined) delete next.budget_tokens;
    onChange(Object.keys(next).length ? next : step ? null : undefined);
  };
  return (
    <>
      <Field
        label="Reasoning"
        htmlFor={`${prefix}-reasoning`}
        hint="Effort works on every provider that can reason."
      >
        <select
          id={`${prefix}-reasoning`}
          className={INPUT_CLASS}
          value={current}
          onChange={(e) => pick(e.target.value)}
        >
          {step && <option value="inherit">The agent's setting</option>}
          <option value="off">Off</option>
          {EFFORTS.map((effort) => (
            <option key={effort} value={effort}>
              {effort}
            </option>
          ))}
          {current === 'budget' && <option value="budget">Token budget</option>}
        </select>
      </Field>
      <Disclosure title="Advanced" hint="reasoning token budget">
        <Field
          label="Reasoning budget"
          htmlFor={`${prefix}-reasoning-budget`}
          hint="Tokens, at least 1,024 and below max tokens. For providers that take a budget (Claude, Gemini); wins over effort."
        >
          <NumberInput id={`${prefix}-reasoning-budget`} value={value?.budget_tokens} onChange={budget} />
        </Field>
      </Disclosure>
    </>
  );
}
