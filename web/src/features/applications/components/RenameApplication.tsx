import { useState } from 'react';

import { Button, RenameDialog } from '../../../ui';
import { useApplicationChange } from '../hooks/useApplications';

type Props = { name: string; onRenamed: (name: string) => void };

/** Rename: history follows the application; callers using the old name get 404 until they change. */
export function RenameApplication({ name, onRenamed }: Props) {
  const [open, setOpen] = useState(false);
  const { rename } = useApplicationChange();
  const close = () => {
    setOpen(false);
    rename.reset();
  };
  const note = (
    <>
      <p>Versions, runs, memory and feedback stay with the application.</p>
      <p className="mt-2 text-warn">
        Consuming systems call it by name: calls to <span className="font-mono">/applications/{name}</span>{' '}
        get 404 until they use the new name.
      </p>
    </>
  );
  return (
    <>
      <Button onClick={() => setOpen(true)}>Rename</Button>
      {open && (
        <RenameDialog
          name={name}
          note={note}
          pending={rename.isPending}
          error={rename.error?.message}
          onClose={close}
          onRename={(next) =>
            rename.mutate({ source: name, name: next }, { onSuccess: (a) => onRenamed(a.name) })
          }
        />
      )}
    </>
  );
}
