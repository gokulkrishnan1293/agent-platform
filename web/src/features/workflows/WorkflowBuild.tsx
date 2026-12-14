import { useState } from 'react';

import type { ApplicationDefinition } from '../../lib/contracts';
import { Button } from '../../ui';
import type { Validation } from '../agents';
import { BuildFrame } from '../builder';
import { useLiveChanges } from './changes/useLiveChanges';
import { WorkflowBar } from './changes/WorkflowBar';
import { WorkflowPalette } from './canvas/WorkflowPalette';
import { addAgentStep, addToolStep } from './edit';
import { WorkflowInspector } from './inspector/WorkflowInspector';
import { WorkflowStage } from './WorkflowStage';

type Def = ApplicationDefinition;
type Props = {
  name: string;
  /** The live version to compare with; null while viewing a version or with nothing live. */
  live: string | null;
  definition: Def;
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (change: (d: Def) => Def) => void;
  onPublish: () => void;
};

/** The application's Build tab at full height: palette · workflow canvas (or JSON) with its bar · inspector. */
export function WorkflowBuild({ name, live, definition, validation, readOnly, onChange, onPublish }: Props) {
  const [selected, setSelected] = useState<string | null>(null);
  const [json, setJson] = useState(false);
  const [showChanges, setShowChanges] = useState(true);
  const changes = useLiveChanges(name, live, definition);
  const comparing = !!live && showChanges;
  const add = (make: (d: Def) => [Def, string]) => {
    const [next, id] = make(definition);
    onChange(() => next);
    setSelected(id);
  };
  const count = definition.steps.length;
  return (
    <BuildFrame
      palette={
        <WorkflowPalette
          disabled={readOnly}
          onAddAgent={(agent, version) => add((d) => addAgentStep(d, agent, version))}
          onAddTool={(tool, version) => add((d) => addToolStep(d, tool, version))}
        />
      }
      title={`${json ? 'Definition' : 'Workflow'} · ${count} ${count === 1 ? 'step' : 'steps'}`}
      controls={
        <>
          {live && (
            <label className="flex items-center gap-1.5 rounded-lg border border-line bg-surface px-2.5 py-1.5 text-[13px]">
              <input
                type="checkbox"
                checked={showChanges}
                onChange={(e) => setShowChanges(e.target.checked)}
              />
              Show changes vs live
            </label>
          )}
          <Button onClick={() => setJson((v) => !v)} aria-pressed={json}>
            {json ? 'Canvas' : 'JSON'}
          </Button>
        </>
      }
      canvas={
        <WorkflowStage
          json={json}
          definition={definition}
          validation={validation}
          readOnly={readOnly}
          selected={selected}
          onSelect={setSelected}
          changes={comparing ? changes.byStep : undefined}
          onChange={onChange}
        />
      }
      bar={
        <WorkflowBar
          problems={validation?.problems ?? []}
          changes={comparing ? changes.list : null}
          live={live}
          onSelect={(step) => {
            setJson(false);
            setSelected(step);
          }}
          onPublish={onPublish}
        />
      }
      inspector={
        <WorkflowInspector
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
