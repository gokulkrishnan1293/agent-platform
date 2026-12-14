import { useState } from 'react';
import { SaveAsCase } from '../evals';
import { CorrectOutput, FeedbackOutcomes, useRunFeedback } from '../memory';
import { Button, CodeBlock } from '../../ui';
import type { Run } from './api';

/** A succeeded run's output with its item outcomes, and the actions that learn from it. */
export function RunOutput({ run }: { run: Run }) {
  const [saving, setSaving] = useState(false);
  const [correcting, setCorrecting] = useState(false);
  const playground = run.mode === 'playground';
  const feedback = useRunFeedback(run.id, playground);
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-medium">Output</h3>
        <span className="flex flex-wrap gap-2">
          {playground && (
            <Button disabled={!feedback.data} onClick={() => setCorrecting(true)}>
              Correct output
            </Button>
          )}
          {run.agent && <Button onClick={() => setSaving(true)}>Save as eval case</Button>}
          <Button onClick={() => void navigator.clipboard.writeText(JSON.stringify(run.output, null, 2))}>
            Copy output
          </Button>
        </span>
      </div>
      <CodeBlock value={run.output} />
      {playground && <FeedbackOutcomes runId={run.id} items={run.items ?? []} />}
      {saving && run.agent && (
        <SaveAsCase agent={run.agent} runId={run.id} output={run.output} onClose={() => setSaving(false)} />
      )}
      {correcting && feedback.data && (
        <CorrectOutput
          runId={run.id}
          output={run.output}
          collections={feedback.data.collections}
          onClose={() => setCorrecting(false)}
        />
      )}
    </>
  );
}
