import { useState } from 'react';
import { SaveAsCase } from '../../evals';
import { Button } from '../../../ui';
import type { Run } from '../api';

/** Save an agent's finished run as an eval case, from the inspector's header. */
export function SaveRunAsCase({ run }: { run: Run }) {
  const [open, setOpen] = useState(false);
  if (!run.agent || run.status !== 'succeeded') return null;
  return (
    <>
      <Button onClick={() => setOpen(true)}>Save as eval case</Button>
      {open && (
        <SaveAsCase agent={run.agent} runId={run.id} output={run.output} onClose={() => setOpen(false)} />
      )}
    </>
  );
}
