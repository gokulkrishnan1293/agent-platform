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
    <div className="grid grid-cols-[13rem_1fr_22rem] gap-5">
      <Palette
        disabled={readOnly}
        onAddAgentStep={() => add((d) => addAgentStep(d))}
        onAddTool={(name, version) => add((d) => addToolStep(d, name, version))}
      />
      <section className="flex min-w-0 flex-col gap-2">
        <div className="flex justify-end">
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
