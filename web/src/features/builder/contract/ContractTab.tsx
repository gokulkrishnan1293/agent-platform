import type { AgentDefinition, JsonSchema } from '../../../lib/contracts';
import { Field, JsonEditor, Panel } from '../../../ui';
import type { Problem } from '../../agents';
import { ItemCollections } from './ItemCollections';
import { SampleCheck } from './SampleCheck';

type Props = {
  definition: AgentDefinition;
  problems: Problem[];
  readOnly: boolean;
  onChange: (change: (d: AgentDefinition) => AgentDefinition) => void;
};

const SIDES = [
  { key: 'input_schema', title: 'Input schema', hint: 'What a run is given.' },
  { key: 'output_schema', title: 'Output schema', hint: 'What a run returns. Item collections live here.' },
] as const;

/** JSON Schema editors for the agent's contract, its item collections, and a live sample check. */
export function ContractTab({ definition, problems, readOnly, onChange }: Props) {
  return (
    <div className="grid gap-5 lg:grid-cols-2">
      {SIDES.map((side) => {
        const mine = problems.filter((p) => p.step === null && p.field?.startsWith(side.key));
        return (
          <Panel key={side.key}>
            <div className="flex flex-col gap-4">
              <h3 className="font-serif text-xl">{side.title}</h3>
              <Field
                label="JSON Schema"
                htmlFor={side.key}
                hint={side.hint}
                error={mine.map((p) => p.message).join('; ') || undefined}
              >
                <JsonEditor
                  id={side.key}
                  rows={14}
                  disabled={readOnly}
                  value={definition[side.key]}
                  onChange={(schema) => onChange((d) => ({ ...d, [side.key]: schema as JsonSchema }))}
                />
              </Field>
              {side.key === 'output_schema' && <ItemCollections schema={definition.output_schema} />}
              <Field label="Sample" htmlFor={`${side.key}-sample`}>
                <SampleCheck id={`${side.key}-sample`} schema={definition[side.key]} />
              </Field>
            </div>
          </Panel>
        );
      })}
    </div>
  );
}
