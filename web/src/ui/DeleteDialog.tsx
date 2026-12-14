import { type FormEvent, useState } from 'react';

import { Button } from './Button';
import { Field, INPUT_CLASS } from './Field';
import { Modal } from './Modal';

type Props = {
  kind: 'agent' | 'application';
  name: string;
  /** Applications that block the delete, from a refused attempt; when set, no delete is offered. */
  blockedBy: string[] | null;
  pending: boolean;
  error: string | null;
  onDelete: () => void;
  onClose: () => void;
};

/** Confirm a delete by typing the name (docs/10-ui.md#rename-and-delete-dialogs). */
export function DeleteDialog({ kind, name, blockedBy, pending, error, onDelete, onClose }: Props) {
  const [typed, setTyped] = useState('');
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (typed === name) onDelete();
  };
  const footer = (
    <>
      <Button onClick={onClose}>{blockedBy ? 'Close' : 'Cancel'}</Button>
      {!blockedBy && (
        <Button variant="danger" type="submit" form="delete-form" disabled={pending || typed !== name}>
          Delete {kind}
        </Button>
      )}
    </>
  );
  return (
    <Modal title={`Delete ${name}`} onClose={onClose} footer={footer}>
      {blockedBy ? (
        <div className="flex flex-col gap-2 text-sm text-ink-2">
          <p>{name} can&apos;t be deleted while the live version of these applications runs it:</p>
          <ul className="list-inside list-disc font-mono text-xs">
            {blockedBy.map((app) => (
              <li key={app}>{app}</li>
            ))}
          </ul>
          <p>Publish a version without it, or delete the application, first.</p>
        </div>
      ) : (
        <form id="delete-form" onSubmit={submit} noValidate className="flex flex-col gap-4">
          <p className="text-sm text-ink-2">
            The {kind} leaves every list and its name becomes free. Its runs, versions and memory are kept for
            history. There is no undelete.
          </p>
          <Field label={`Type ${name} to confirm`} htmlFor="delete-name">
            <input
              id="delete-name"
              className={`${INPUT_CLASS} font-mono`}
              value={typed}
              onChange={(e) => setTyped(e.target.value)}
            />
          </Field>
          {error && <p className="text-sm text-danger">{error}</p>}
        </form>
      )}
    </Modal>
  );
}
