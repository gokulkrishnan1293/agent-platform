import type { AgentDefinition, Step } from '../../../lib/contracts';
import type { Validation } from '../../agents';
import { moveStep, removeStep, updateStep } from '../definition/edit';
import { LOCKED_STEPS } from '../nodes/nodeData';
import { AgentSettings } from './AgentSettings';
import { StepInspector } from './StepInspector';

type Props = {
  definition: AgentDefinition;
  validation: Validation | undefined;
  selected: string | null;
  readOnly: boolean;
  onChange: (change: (d: AgentDefinition) => AgentDefinition) => void;
  onSelect: (id: string | null) => void;
};

/** Settings for the selected step, a locked step's description, or the agent's own settings. */
export function Inspector({ definition, validation, selected, readOnly, onChange, onSelect }: Props) {
  const locked = LOCKED_STEPS.find((s) => s.id === selected);
  const step = definition.steps.find((s) => s.id === selected);
  const change = (fn: (s: Step) => Step) => onChange((d) => updateStep(d, selected ?? '', fn));
  const rename = (id: string) => {
    onChange((d) => updateStep(d, selected ?? '', (s) => ({ ...s, id })));
    onSelect(id);
  };
  return (
    <aside
      aria-label="Inspector"
      className="flex min-w-0 flex-col gap-4 rounded-2xl border border-line bg-surface p-5 shadow-sm"
    >
      <fieldset disabled={readOnly} className="flex min-w-0 flex-col gap-4">
        {locked && (
          <div className="flex flex-col gap-2">
            <h3 className="font-mono text-base">{locked.id}</h3>
            <p className="text-sm text-ink-2">{locked.note}</p>
            <p className="text-xs text-muted">
              Added by the runtime. It can be inspected, not removed or moved.
            </p>
          </div>
        )}
        {step && (
          <StepInspector
            key={step.id}
            step={step}
            definition={definition}
            validation={validation}
            onChange={change}
            onRename={rename}
            onMove={(delta) => onChange((d) => moveStep(d, step.id, delta))}
            onRemove={() => {
              onChange((d) => removeStep(d, step.id));
              onSelect(null);
            }}
          />
        )}
        {!locked && !step && (
          <AgentSettings definition={definition} validation={validation} onChange={onChange} />
        )}
      </fieldset>
    </aside>
  );
}
