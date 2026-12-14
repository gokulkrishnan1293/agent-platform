import { useState } from 'react';

import type { AgentDefinition } from '../../../lib/contracts';
import { Button } from '../../../ui';
import type { Validation } from '../../agents';
import { StepCanvas } from '../canvas/StepCanvas';
import { addAgentStep, addToolStep, removeStep } from '../definition/edit';
import { Inspector } from '../inspector/Inspector';
import { JsonView } from './JsonView';
import { Palette } from './Palette';

type Props = {
  definition: AgentDefinition;
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (change: (d: AgentDefinition) => AgentDefinition) => void;
};

/** Palette · canvas (or JSON) · inspector. Every edit is saved and re-validated. */
export function BuildTab({ definition, validation, readOnly, onChange }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [json, setJson] = useState(false);
  const add = (make: (d: AgentDefinition) => [AgentDefinition, string]) => {
    const [next, id] = make(definition);
    onChange(() => next);
    setSelected(id);
  };
  return (
    <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[12rem_minmax(0,1fr)_20rem] xl:grid-cols-[13rem_minmax(0,1fr)_22rem]">
      <Palette
        disabled={readOnly}
        onAddAgentStep={() => add((d) => addAgentStep(d))}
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
          <JsonView definition={definition} readOnly={readOnly} onChange={(d) => onChange(() => d)} />
        ) : (
          <StepCanvas
            definition={definition}
            problems={validation?.problems ?? []}
            selected={selected}
            onSelect={setSelected}
            onDelete={
              readOnly
                ? undefined
                : (id) => {
                    onChange((d) => removeStep(d, id));
                    setSelected(null);
                  }
            }
          />
        )}
      </section>
      <Inspector
        definition={definition}
        validation={validation}
        selected={selected}
        readOnly={readOnly}
        onChange={onChange}
        onSelect={setSelected}
      />
    </div>
  );
}
