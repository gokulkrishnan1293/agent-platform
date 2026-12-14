import type { AgentDefinition } from '../../../lib/contracts';
import { JsonEditor } from '../../../ui';

type Props = { definition: AgentDefinition; readOnly: boolean; onChange: (d: AgentDefinition) => void };

/** The same definition as JSON. Edits apply once they parse; the server validates them like canvas edits. */
export function JsonView({ definition, readOnly, onChange }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <p className="text-xs text-muted">
        The definition is the source of truth; the canvas is drawn from it.
      </p>
      <JsonEditor
        id="definition-json"
        label="Agent definition (JSON)"
        rows={32}
        disabled={readOnly}
        value={definition}
        onChange={(value) => {
          if (value && typeof value === 'object' && Array.isArray((value as AgentDefinition).steps)) {
            onChange(value as AgentDefinition);
          }
        }}
      />
    </div>
  );
}
