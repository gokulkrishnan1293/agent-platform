import type { ApplicationDefinition } from '../../../lib/contracts';
import { Field, JsonEditor } from '../../../ui';
import type { Validation } from '../../agents';
import { ProblemList } from '../../builder/inspector/ProblemList';
import { lastSteps } from '../order';

type Props = {
  definition: ApplicationDefinition;
  validation: Validation | undefined;
  readOnly: boolean;
  onChange: (output: ApplicationDefinition['output']) => void;
};

/** With no step selected: the workflow's own problems and the output mapping. */
export function OutputPanel({ definition, validation, readOnly, onChange }: Props) {
  const last = lastSteps(definition.steps);
  const fallback = last.length === 1 ? `$steps.${last[0]}` : null;
  return (
    <div className="flex flex-col gap-4">
      <h3 className="font-serif text-xl">Workflow</h3>
      <ProblemList problems={(validation?.problems ?? []).filter((p) => p.step === null)} />
      <Field
        label="Output"
        htmlFor="workflow-output"
        hint={
          <>
            A reference, or an object of references, matching the output schema. Empty:{' '}
            {fallback ? <code>{fallback}</code> : 'required when several steps end the workflow'}.
          </>
        }
      >
        <JsonEditor
          id="workflow-output"
          rows={8}
          disabled={readOnly}
          value={definition.output ?? null}
          onChange={(output) => onChange((output ?? undefined) as ApplicationDefinition['output'])}
        />
      </Field>
      <p className="text-xs text-muted">
        References: {(validation?.outputs ?? []).map((o) => o.ref).join(', ') || 'none yet'}
      </p>
    </div>
  );
}
