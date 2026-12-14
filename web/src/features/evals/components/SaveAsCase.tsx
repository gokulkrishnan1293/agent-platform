import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';

import { Button, Field, INPUT_CLASS, JsonEditor, Modal } from '../../../ui';
import { runToCase } from '../api';
import { useEvalSets } from '../hooks/useEvals';

type Props = { agent: string; runId: string; output: unknown; onClose: () => void };

/** Save a playground run as an eval case, after correcting its output into the expected one. */
export function SaveAsCase({ agent, runId, output, onClose }: Props) {
  const sets = useEvalSets(agent);
  const [setId, setSetId] = useState<string>();
  const [expected, setExpected] = useState(output);
  const chosen = setId ?? sets.data?.[0]?.id;
  const save = useMutation({
    mutationFn: () => runToCase(runId, { eval_set: chosen ?? '', expected, tags: [] }),
    onSuccess: onClose,
  });
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" disabled={!chosen || save.isPending} onClick={() => save.mutate()}>
        Save case
      </Button>
    </>
  );
  return (
    <Modal title="Save as eval case" onClose={onClose} footer={footer}>
      <div className="flex flex-col gap-4">
        {sets.data?.length === 0 && (
          <p className="text-sm text-muted">Add an eval set in the Evals tab first.</p>
        )}
        <Field label="Eval set" htmlFor="case-set">
          <select
            id="case-set"
            className={INPUT_CLASS}
            value={chosen ?? ''}
            onChange={(e) => setSetId(e.target.value)}
          >
            {(sets.data ?? []).map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </Field>
        <Field
          label="Expected output"
          htmlFor="case-corrected"
          hint="Correct the run's output where it was wrong."
        >
          <JsonEditor id="case-corrected" value={expected} rows={12} onChange={setExpected} />
        </Field>
        {save.isError && <p className="text-sm text-danger">{save.error.message}</p>}
      </div>
    </Modal>
  );
}
