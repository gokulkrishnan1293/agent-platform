import { useState } from 'react';

import { Button, DeleteDialog } from '../../../ui';
import { useApplicationChange } from '../hooks/useApplications';

type Props = { name: string; onDeleted: () => void };

/** Delete (archive): runs and feedback calls for it get 404 from then on. */
export function DeleteApplication({ name, onDeleted }: Props) {
  const [open, setOpen] = useState(false);
  const { remove } = useApplicationChange();
  const close = () => {
    setOpen(false);
    remove.reset();
  };
  return (
    <>
      <Button onClick={() => setOpen(true)}>Delete</Button>
      {open && (
        <DeleteDialog
          kind="application"
          name={name}
          blockedBy={null}
          pending={remove.isPending}
          error={remove.error?.message ?? null}
          onClose={close}
          onDelete={() => remove.mutate(name, { onSuccess: onDeleted })}
        />
      )}
    </>
  );
}
