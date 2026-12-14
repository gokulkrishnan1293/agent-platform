import { useState } from 'react';

import type { ApplicationDefinition } from '../../lib/contracts';
import { Button, JsonEditor } from '../../ui';
import type { Validation } from '../agents';
import { WorkflowCanvas } from './canvas/WorkflowCanvas';
import { WorkflowPalette } from './canvas/WorkflowPalette';
import { addAgentStep, addToolStep, connect, disconnect, removeStep, renameStep, updateStep } from './edit';
import { OutputPanel } from './inspector/OutputPanel';
import { StepPanel } from './inspector/StepPanel';

type Def = ApplicationDefinition;
type Props = {
  definition: Def;
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (change: (d: Def) => Def) => void;
};

/** The application's Build tab: palette · workflow canvas (or JSON) · inspector, autosaved like an agent. */
export function WorkflowBuild({ definition, validation, readOnly, onChange }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [json, setJson] = useState(false);
  const add = (make: (d: Def) => [Def, string]) => {
    const [next, id] = make(definition);
    onChange(() => next);
    setSelected(id);
  };
  const remove = (id: string) => {
    onChange((d) => removeStep(d, id));
    setSelected(null);
  };
  const step = definition.steps.find((s) => s.id === selected);
  const edit = readOnly ? undefined : onChange;
  return (
    <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[12rem_minmax(0,1fr)_20rem] xl:grid-cols-[13rem_minmax(0,1fr)_22rem]">
      <WorkflowPalette
        disabled={readOnly}
        onAddAgent={(name, version) => add((d) => addAgentStep(d, name, version))}
        onAddTool={(name, version) => add((d) => addToolStep(d, name, version))}
      />
      <section className="flex min-w-0 flex-col overflow-hidden rounded-2xl border border-line bg-card shadow-sm">
        <div className="flex items-center justify-between border-b border-line bg-surface px-4 py-2">
          <span className="text-sm font-medium text-muted">
            {json ? 'Definition' : 'Workflow'} · {definition.steps.length}{' '}
            {definition.steps.length === 1 ? 'step' : 'steps'}
          </span>
          <Button onClick={() => setJson((v) => !v)} aria-pressed={json}>
            {json ? 'Canvas' : 'JSON'}
          </Button>
        </div>
        {json ? (
          <div className="p-4">
            <JsonEditor
              id="workflow-json"
              label="Workflow definition"
              rows={28}
              disabled={readOnly}
              value={definition}
              onChange={(d) => onChange(() => d as Def)}
            />
          </div>
        ) : (
          <WorkflowCanvas
            definition={definition}
            problems={validation?.problems ?? []}
            selected={selected}
            onSelect={setSelected}
            onConnect={edit && ((s, t) => onChange((d) => connect(d, s, t)))}
            onDisconnect={edit && ((s, t) => onChange((d) => disconnect(d, s, t)))}
            onDelete={edit && remove}
          />
        )}
      </section>
      <aside aria-label="Inspector" className="rounded-2xl border border-line bg-surface p-4 shadow-sm">
        {step ? (
          <StepPanel
            key={step.id}
            step={step}
            steps={definition.steps}
            validation={validation}
            readOnly={readOnly}
            onChange={(change) => onChange((d) => updateStep(d, step.id, change))}
            onRename={(id) => {
              onChange((d) => renameStep(d, step.id, id));
              setSelected(id);
            }}
            onRemove={() => remove(step.id)}
          />
        ) : (
          <OutputPanel
            definition={definition}
            validation={validation}
            readOnly={readOnly}
            onChange={(output) => onChange((d) => ({ ...d, output }))}
          />
        )}
      </aside>
    </div>
  );
}
