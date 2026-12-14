import { useState } from 'react';

import type { JsonSchema, Step, WorkflowStep } from '../../../lib/contracts';
import { Button, Field, INPUT_CLASS } from '../../../ui';
import { useAgentVersion, type Validation } from '../../agents';
import { InputsEditor } from '../../builder/inspector/InputsEditor';
import { ProblemList } from '../../builder/inspector/ProblemList';
import { pickToolVersion } from '../../builder/inspector/toolVersion';
import { useTool } from '../../tools';
import { AgentPin } from './AgentPin';
import { StepOrder } from './StepOrder';

type Props = {
  step: WorkflowStep;
  steps: WorkflowStep[];
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (change: (step: WorkflowStep) => WorkflowStep) => void;
  onRename: (id: string) => void;
  onRemove: () => void;
};

/** One step: its id, what it runs, its order, and its inputs (one row per field of what it calls). */
export function StepPanel({ step, steps, validation, readOnly, onChange, onRename, onRemove }: Props) {
  const [id, setId] = useState(step.id);
  const tool = useTool(step.type === 'tool' ? step.tool.name : '');
  const pinned = useAgentVersion(
    step.type === 'agent' ? step.agent.name : '',
    step.type === 'agent' ? step.agent.version : null,
  );
  const schema: JsonSchema | undefined =
    step.type === 'tool'
      ? pickToolVersion(tool.data?.versions ?? [], step.tool.version)?.input_schema
      : pinned.data?.definition.input_schema;
  const options = validation?.references[step.id] ?? [];
  const set = (next: WorkflowStep) => onChange(() => next);
  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-xs text-muted">
          {step.type === 'agent' ? `agent ${step.agent.name}` : `tool ${step.tool.name}@${step.tool.version}`}
        </span>
        {!readOnly && (
          <Button className="ml-auto" onClick={onRemove}>
            Remove
          </Button>
        )}
      </div>
      <ProblemList problems={(validation?.problems ?? []).filter((p) => p.step === step.id)} />
      <Field label="Step id" htmlFor="step-id">
        <input
          id="step-id"
          disabled={readOnly}
          className={`${INPUT_CLASS} font-mono text-xs`}
          value={id}
          onChange={(e) => setId(e.target.value)}
          onBlur={() => (/^[a-z][a-z0-9_]*$/.test(id) && id !== step.id ? onRename(id) : setId(step.id))}
        />
      </Field>
      {step.type === 'agent' && <AgentPin step={step} readOnly={readOnly} onChange={set} />}
      <StepOrder step={step} steps={steps} options={options} readOnly={readOnly} onChange={set} />
      <section className="flex flex-col gap-2">
        <h4 className="text-xs font-medium tracking-wide text-muted uppercase">Inputs</h4>
        <InputsEditor
          step={step as unknown as Step}
          options={options}
          toolSchema={schema}
          onChange={(change) => onChange((s) => change(s as unknown as Step) as unknown as WorkflowStep)}
        />
      </section>
    </div>
  );
}
