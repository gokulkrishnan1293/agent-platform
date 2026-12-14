import type { AgentDefinition } from '../../../lib/contracts';
import { Disclosure, Field, INPUT_CLASS } from '../../../ui';
import type { Validation } from '../../agents';
import { MemoryFields } from './MemoryFields';
import { ModelFields } from './ModelFields';
import { NumberInput } from './NumberInput';
import { ProblemList } from './ProblemList';
import { RefSelect } from './RefSelect';

type Props = {
  definition: AgentDefinition;
  validation: Validation | undefined;
  onChange: (change: (d: AgentDefinition) => AgentDefinition) => void;
};

/** Agent-wide settings, shown when no step is selected: the essentials open, limits and memory folded. */
export function AgentSettings({ definition, validation, onChange }: Props) {
  const limits = definition.limits ?? {};
  const set = (patch: Partial<AgentDefinition>) => onChange((d) => ({ ...d, ...patch }));
  return (
    <div className="flex flex-col gap-4">
      <div>
        <p className="text-[11px] font-semibold tracking-[0.08em] text-muted uppercase">Whole agent</p>
        <h3 className="font-serif text-2xl">{definition.name}</h3>
        <p className="text-xs text-muted">Select a step on the canvas for its settings.</p>
      </div>
      <ProblemList problems={(validation?.problems ?? []).filter((p) => p.step === null)} />
      <Field label="Description" htmlFor="agent-description">
        <textarea
          id="agent-description"
          rows={2}
          maxLength={500}
          className={INPUT_CLASS}
          value={definition.description ?? ''}
          onChange={(e) => set({ description: e.target.value || undefined })}
        />
      </Field>
      <ModelFields prefix="agent" value={definition.model} onChange={(model) => set({ model })} />
      <Field label="Run output" htmlFor="agent-output" hint="What becomes the run output.">
        <RefSelect
          id="agent-output"
          value={definition.output}
          options={validation?.outputs ?? []}
          accepts={null}
          empty="The last step's output"
          onChange={(output) => set({ output })}
        />
      </Field>
      <Disclosure title="Limits" hint="token budget, timeout">
        <div className="grid grid-cols-2 gap-2">
          <Field label="Token budget" htmlFor="agent-max-tokens">
            <NumberInput
              id="agent-max-tokens"
              value={limits.max_tokens}
              onChange={(max_tokens) => set({ limits: { ...limits, max_tokens } })}
            />
          </Field>
          <Field label="Timeout (s)" htmlFor="agent-timeout">
            <NumberInput
              id="agent-timeout"
              value={limits.timeout_s}
              onChange={(timeout_s) => set({ limits: { ...limits, timeout_s } })}
            />
          </Field>
        </div>
      </Disclosure>
      <Disclosure title="Memory" hint="task keys, recall, promotion">
        <MemoryFields value={definition.memory} onChange={(memory) => set({ memory })} />
      </Disclosure>
      <p className="text-xs text-muted">Contracts are edited in the Contract tab; the eval gate in Evals.</p>
    </div>
  );
}
