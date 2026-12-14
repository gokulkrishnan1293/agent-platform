import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';

import { Button, DeleteDialog } from '../../../ui';
import { blockingApplications, useAgentLifecycle } from '../hooks/useAgentLifecycle';

/** Delete (archive), then close the drawer; refused while an application's live version runs it. */
export function DeleteAgent({ name }: { name: string }) {
  const [open, setOpen] = useState(false);
  const { remove } = useAgentLifecycle(name);
  const [, setParams] = useSearchParams();
  const close = () => {
    setOpen(false);
    remove.reset();
  };
  return (
    <>
      <Button onClick={() => setOpen(true)}>Delete</Button>
      {open && (
        <DeleteDialog
          kind="agent"
          name={name}
          blockedBy={blockingApplications(remove.error)}
          pending={remove.isPending}
          error={remove.error?.message ?? null}
          onClose={close}
          onDelete={() => remove.mutate(undefined, { onSuccess: () => setParams({}) })}
        />
      )}
    </>
  );
}
