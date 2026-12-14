import { type FormEvent, type ReactNode, useState } from 'react';

import { Button } from './Button';
import { Field, INPUT_CLASS } from './Field';
import { Modal } from './Modal';

const SLUG = /^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$/;

type Props = {
  name: string;
  /** What stays with it, and what a rename breaks. */
  note: ReactNode;
  pending: boolean;
  /** Why the API refused, already worded for the reader. */
  error: ReactNode;
  onClose: () => void;
  onRename: (next: string) => void;
};

/** Asks for the new name (a slug) and hands it on; the caller saves it. */
export function RenameDialog({ name, note, pending, error, onClose, onRename }: Props) {
  const [next, setNext] = useState(name);
  const invalid = !SLUG.test(next);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!invalid) onRename(next);
  };
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" type="submit" form="rename-form" disabled={pending || invalid}>
        Rename
      </Button>
    </>
  );
  return (
    <Modal title={`Rename ${name}`} onClose={onClose} footer={footer}>
      <form id="rename-form" onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field
          label="New name"
          htmlFor="rename-name"
          error={invalid ? 'Lowercase letters, digits and _' : undefined}
        >
          <input
            id="rename-name"
            className={`${INPUT_CLASS} font-mono`}
            value={next}
            onChange={(e) => setNext(e.target.value)}
          />
        </Field>
        <div className="text-sm text-ink-2">{note}</div>
        {error && <div className="text-sm text-danger">{error}</div>}
      </form>
    </Modal>
  );
}
