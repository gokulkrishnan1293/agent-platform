import type { ModelSettings } from '../../../lib/contracts';
import { Field } from '../../../ui';
import { ModelPicker } from './ModelPicker';
import { NumberInput } from './NumberInput';
import { ReasoningField } from './ReasoningField';

type Props = {
  prefix: string;
  value: ModelSettings;
  onChange: (value: ModelSettings) => void;
  inherit?: string;
};

const clean = (settings: ModelSettings): ModelSettings =>
  Object.fromEntries(Object.entries(settings).filter(([, v]) => v !== undefined)) as ModelSettings;

/** Model, temperature, max tokens and reasoning; for a step, blank fields inherit the agent's defaults. */
export function ModelFields({ prefix, value, onChange, inherit }: Props) {
  const set = (patch: ModelSettings) => onChange(clean({ ...value, ...patch }));
  return (
    <div className="flex flex-col gap-2">
      <Field label="Model" htmlFor={`${prefix}-model`}>
        <ModelPicker
          id={`${prefix}-model`}
          value={value.name}
          inherit={inherit}
          onChange={(name) => set({ name })}
        />
      </Field>
      <div className="grid grid-cols-2 gap-2">
        <Field label="Temperature" htmlFor={`${prefix}-temperature`}>
          <NumberInput
            id={`${prefix}-temperature`}
            step={0.1}
            value={value.temperature}
            onChange={(temperature) => set({ temperature })}
          />
        </Field>
        <Field label="Max tokens" htmlFor={`${prefix}-max-tokens`}>
          <NumberInput
            id={`${prefix}-max-tokens`}
            value={value.max_tokens}
            onChange={(max_tokens) => set({ max_tokens })}
          />
        </Field>
      </div>
      <ReasoningField
        prefix={prefix}
        value={value.reasoning}
        step={inherit !== undefined}
        onChange={(reasoning) => set({ reasoning })}
      />
    </div>
  );
}
