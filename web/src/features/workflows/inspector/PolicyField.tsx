import type { AgentDefinition } from '../../../lib/contracts';
import { Button, JsonEditor } from '../../../ui';
import { policyTemplate } from './policyTemplate';
import type { FeedbackPolicy } from '../../applications/types';

type Props = {
  policy: FeedbackPolicy | null;
  definition?: AgentDefinition;
  onChange: (policy: FeedbackPolicy | null) => void;
};

/** The feedback policy as JSON, or none (the agent's defaults); a new one starts from the version's collections. */
export function PolicyField({ policy, definition, onChange }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium tracking-wide text-muted uppercase">Feedback policy</span>
        {policy ? (
          <Button onClick={() => onChange(null)}>Use agent defaults</Button>
        ) : (
          <Button onClick={() => onChange(policyTemplate(definition))}>Set a policy</Button>
        )}
      </div>
      {policy ? (
        <JsonEditor
          id="pin-policy"
          label="Feedback policy"
          value={policy}
          rows={12}
          onChange={(v) => onChange(v as FeedbackPolicy)}
        />
      ) : (
        <p className="text-xs text-muted">
          None: final answers must match the agent&apos;s output contract, are compared with the agent&apos;s
          item-collection settings, and episodes wait 30 days for feedback.
        </p>
      )}
      {policy && (
        <p className="text-xs text-muted">
          <span className="font-mono">mapper</span> names a tool that turns the application&apos;s final
          answer into the agent&apos;s output; <span className="font-mono">collections</span> replace the
          agent&apos;s match and compare settings for the collections they name.
        </p>
      )}
    </div>
  );
}
