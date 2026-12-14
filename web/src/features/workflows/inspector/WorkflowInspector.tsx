import type { ApplicationDefinition } from '../../../lib/contracts';
import type { Validation } from '../../agents';
import { removeStep, renameStep, updateStep } from '../edit';
import { OutputPanel } from './OutputPanel';
import { StepPanel } from './StepPanel';

type Def = ApplicationDefinition;
type Props = {
  definition: Def;
  validation: Validation | undefined;
  selected: string | null;
  readOnly: boolean;
  onChange: (change: (d: Def) => Def) => void;
  onSelect: (id: string | null) => void;
};

/** The selected step's settings, with a link at the foot to the whole application (problems, output
 *  mapping); with nothing selected, the whole application. */
export function WorkflowInspector({ definition, validation, selected, readOnly, onChange, onSelect }: Props) {
  const step = definition.steps.find((s) => s.id === selected);
  if (!step) {
    return (
      <aside aria-label="Inspector" className="p-5">
        <OutputPanel
          definition={definition}
          validation={validation}
          readOnly={readOnly}
          onChange={(output) => onChange((d) => ({ ...d, output }))}
        />
      </aside>
    );
  }
  return (
    <aside aria-label="Inspector" className="flex flex-col gap-4 p-5">
      <div>
        <p className="text-[11px] font-semibold tracking-[0.08em] text-accent-ink uppercase">
          Selected · {step.type} step
        </p>
        <h3 className="font-serif text-[1.75rem] leading-tight break-all">{step.id}</h3>
      </div>
      <StepPanel
        key={step.id}
        step={step}
        steps={definition.steps}
        validation={validation}
        readOnly={readOnly}
        onChange={(change) => onChange((d) => updateStep(d, step.id, change))}
        onRename={(id) => {
          onChange((d) => renameStep(d, step.id, id));
          onSelect(id);
        }}
        onRemove={() => {
          onChange((d) => removeStep(d, step.id));
          onSelect(null);
        }}
      />
      <button
        type="button"
        onClick={() => onSelect(null)}
        className="self-start border-t border-line-2 pt-3 text-[13px] text-link hover:underline"
      >
        Whole application: output mapping and problems →
      </button>
    </aside>
  );
}
