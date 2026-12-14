import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Button, RenameDialog } from '../../../ui';
import { blockingApplications, useAgentLifecycle } from '../hooks/useAgentLifecycle';

/** Rename: history follows the agent; refused while applications pin it by name. */
export function RenameAgent({ name }: { name: string }) {
  const [open, setOpen] = useState(false);
  const { rename } = useAgentLifecycle(name);
  const [, setParams] = useSearchParams();
  const blockedBy = blockingApplications(rename.error);
  const close = () => {
    setOpen(false);
    rename.reset();
  };
  const error = blockedBy ? (
    <>
      Applications pin agents by name, so {name} can&apos;t be renamed while these use it:{' '}
      <span className="font-mono">{blockedBy.join(', ')}</span>.
    </>
  ) : (
    rename.error?.message
  );
  return (
    <>
      <Button onClick={() => setOpen(true)}>Rename</Button>
      {open && (
        <RenameDialog
          name={name}
          note="Versions, runs, eval sets and memory stay with the agent."
          pending={rename.isPending}
          error={error}
          onClose={close}
          onRename={(next) => rename.mutate(next, { onSuccess: (agent) => setParams({ agent: agent.name }) })}
        />
      )}
    </>
  );
}
