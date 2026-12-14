import type { AgentDefinition, Step } from '../../../lib/contracts';
import { Button } from '../../../ui';
import type { Validation } from '../../agents';
import { useTool } from '../../tools';
import { AgentStepFields } from './AgentStepFields';
import { InputsEditor } from './InputsEditor';
import { ProblemList } from './ProblemList';
import { StepBasics } from './StepBasics';
import { ToolStepFields } from './ToolStepFields';
import { pickToolVersion } from './toolVersion';

type Props = {
  step: Step;
  definition: AgentDefinition;
  validation: Validation | undefined;
  onChange: (change: (step: Step) => Step) => void;
  onRename: (id: string) => void;
  onMove: (delta: -1 | 1) => void;
  onRemove: () => void;
};

export function StepInspector({ step, definition, validation, onChange, onRename, onMove, onRemove }: Props) {
  const tool = useTool(step.type === 'tool' ? step.tool.name : '');
  const version =
    step.type === 'tool' ? pickToolVersion(tool.data?.versions ?? [], step.tool.version) : undefined;
  const options = validation?.references[step.id] ?? [];
  const index = definition.steps.findIndex((s) => s.id === step.id);
  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-center gap-2">
        <h3 className="font-mono text-base break-all">{step.id}</h3>
        <span className="text-xs text-muted">{step.type} step</span>
        <div className="ml-auto flex gap-1">
          <Button aria-label="Move earlier" disabled={index <= 0} onClick={() => onMove(-1)}>
            ←
          </Button>
          <Button
            aria-label="Move later"
            disabled={index >= definition.steps.length - 1}
            onClick={() => onMove(1)}
          >
            →
          </Button>
          <Button onClick={onRemove}>Remove</Button>
        </div>
      </div>
      <ProblemList problems={(validation?.problems ?? []).filter((p) => p.step === step.id)} />
      <StepBasics
        key={step.id}
        step={step}
        options={options}
        onChange={(next) => onChange(() => next)}
        onRename={onRename}
      />
      {step.type === 'tool' ? (
        <ToolStepFields step={step} onChange={(next) => onChange(() => next)} />
      ) : (
        <AgentStepFields
          step={step}
          agentModel={definition.model.name}
          onChange={(next) => onChange(() => next)}
        />
      )}
      <section className="flex flex-col gap-2">
        <h4 className="text-xs font-medium tracking-wide text-muted uppercase">Inputs</h4>
        <InputsEditor step={step} options={options} toolSchema={version?.input_schema} onChange={onChange} />
      </section>
    </div>
  );
}
