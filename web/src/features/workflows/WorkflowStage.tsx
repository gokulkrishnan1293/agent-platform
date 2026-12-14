import type { ApplicationDefinition } from '../../lib/contracts';
import { JsonEditor } from '../../ui';
import type { Validation } from '../agents';
import { WorkflowCanvas } from './canvas/WorkflowCanvas';
import { connect, disconnect, removeStep } from './edit';

type Def = ApplicationDefinition;
type Props = {
  json: boolean;
  definition: Def;
  validation: Validation | undefined;
  readOnly: boolean;
  selected: string | null;
  onSelect: (id: string | null) => void;
  changes: Record<string, string> | undefined;
  onChange: (change: (d: Def) => Def) => void;
};

/** The middle of the Build tab: the workflow canvas, or the definition as JSON. */
export function WorkflowStage({
  json,
  definition,
  validation,
  readOnly,
  selected,
  onSelect,
  changes,
  onChange,
}: Props) {
  const edit = readOnly ? undefined : onChange;
  if (json) {
    return (
      <div className="h-full overflow-y-auto p-4">
        <JsonEditor
          id="workflow-json"
          label="Workflow definition"
          rows={28}
          disabled={readOnly}
          value={definition}
          onChange={(d) => onChange(() => d as Def)}
        />
      </div>
    );
  }
  return (
    <WorkflowCanvas
      definition={definition}
      problems={validation?.problems ?? []}
      selected={selected}
      onSelect={onSelect}
      changes={changes}
      onConnect={edit && ((s, t) => onChange((d) => connect(d, s, t)))}
      onDisconnect={edit && ((s, t) => onChange((d) => disconnect(d, s, t)))}
      onDelete={
        edit &&
        ((id) => {
          onChange((d) => removeStep(d, id));
          onSelect(null);
        })
      }
    />
  );
}
