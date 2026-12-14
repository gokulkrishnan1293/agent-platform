import { useState } from 'react';

import type { AgentDefinition } from '../../../lib/contracts';
import { Button, ProblemsBar } from '../../../ui';
import type { Validation } from '../../agents';
import { StepCanvas } from '../canvas/StepCanvas';
import { addAgentStep, addToolStep, removeStep } from '../definition/edit';
import { Inspector } from '../inspector/Inspector';
import { BuildFrame } from './BuildFrame';
import { JsonView } from './JsonView';
import { Palette } from './Palette';
import { problemItems } from './problemItems';

type Props = {
  definition: AgentDefinition;
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (change: (d: AgentDefinition) => AgentDefinition) => void;
};

/** Palette · canvas (or JSON) with the problems bar · inspector. Every edit is saved and re-validated. */
export function BuildTab({ definition, validation, readOnly, onChange }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [json, setJson] = useState(false);
  const add = (make: (d: AgentDefinition) => [AgentDefinition, string]) => {
    const [next, id] = make(definition);
    onChange(() => next);
    setSelected(id);
  };
  const problems = problemItems(validation?.problems ?? []);
  const errors = problems.filter((p) => p.tone === 'bad').length;
  const count = definition.steps.length;
  return (
    <BuildFrame
      palette={
        <Palette
          disabled={readOnly}
          onAddAgentStep={() => add((d) => addAgentStep(d))}
          onAddTool={(name, version) => add((d) => addToolStep(d, name, version))}
        />
      }
      title={`${json ? 'Definition' : 'Steps'} · ${count} ${count === 1 ? 'step' : 'steps'}`}
      controls={
        <Button onClick={() => setJson((v) => !v)} aria-pressed={json}>
          {json ? 'Canvas' : 'JSON'}
        </Button>
      }
      canvas={
        json ? (
          <div className="h-full overflow-y-auto">
            <JsonView definition={definition} readOnly={readOnly} onChange={(d) => onChange(() => d)} />
          </div>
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
        )
      }
      bar={
        <ProblemsBar
          items={problems}
          summary={`${problems.length} problem${problems.length === 1 ? '' : 's'}${errors < problems.length ? ` (${errors} blocking)` : ''}`}
          tone="bad"
          onSelect={(step) => {
            setJson(false);
            setSelected(step);
          }}
        />
      }
      inspector={
        <Inspector
          definition={definition}
          validation={validation}
          selected={selected}
          readOnly={readOnly}
          onChange={onChange}
          onSelect={setSelected}
        />
      }
    />
  );
}
