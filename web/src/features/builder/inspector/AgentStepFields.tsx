import type { AgentStep } from '../../../lib/contracts';
import { Disclosure, Field, JsonEditor } from '../../../ui';
import { ModelFields } from './ModelFields';
import { NumberInput } from './NumberInput';
import { SkillPicker } from './SkillPicker';
import { ToolChips } from './ToolChips';

type Props = { step: AgentStep; agentModel: string | undefined; onChange: (step: AgentStep) => void };

/** Skill, allowed tools, output schema (the arguments of submit_output), model and loop limits. */
export function AgentStepFields({ step, agentModel, onChange }: Props) {
  const limits = step.limits ?? {};
  const setLimit = (key: keyof typeof limits) => (value: number | undefined) =>
    onChange({ ...step, limits: { ...limits, [key]: value } });
  return (
    <div className="flex flex-col gap-4">
      <SkillPicker value={step.skill} onChange={(skill) => onChange({ ...step, skill })} />
      <Field label="Tools it may call" htmlFor="step-tools">
        <ToolChips value={step.tools ?? []} onChange={(tools) => onChange({ ...step, tools })} />
      </Field>
      <Field
        label="Output schema"
        htmlFor="step-output-schema"
        hint="The model returns this through submit_output."
      >
        <JsonEditor
          id="step-output-schema"
          rows={8}
          value={step.output_schema}
          onChange={(schema) => onChange({ ...step, output_schema: schema as AgentStep['output_schema'] })}
        />
      </Field>
      <ModelFields
        prefix="step"
        value={step.model ?? {}}
        inherit={agentModel ?? ''}
        onChange={(model) => onChange({ ...step, model })}
      />
      <Disclosure title="Limits" hint="turns, tool calls, memory">
        <div className="grid grid-cols-2 gap-2">
          <Field label="Max turns" htmlFor="step-max-turns" hint="Default 10">
            <NumberInput id="step-max-turns" value={limits.max_turns} onChange={setLimit('max_turns')} />
          </Field>
          <Field label="Max tool calls" htmlFor="step-max-tool-calls" hint="Default 30">
            <NumberInput
              id="step-max-tool-calls"
              value={limits.max_tool_calls}
              onChange={setLimit('max_tool_calls')}
            />
          </Field>
        </div>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={step.receive_memory ?? true}
            onChange={(e) => onChange({ ...step, receive_memory: e.target.checked })}
          />
          Receives "What you've learned" (memory)
        </label>
      </Disclosure>
    </div>
  );
}
