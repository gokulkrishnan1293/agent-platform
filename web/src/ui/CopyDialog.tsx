import { type FormEvent, useState } from 'react';

import { Button } from './Button';
import { Field, INPUT_CLASS } from './Field';
import { Modal } from './Modal';

const SLUG = /^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$/;

type Props = {
  kind: 'agent' | 'application';
  source: string;
  description: string;
  /** What the copy's draft starts from, e.g. "version 1.2.0". */
  startsFrom: string;
  /** What stays behind, e.g. "memory, runs and feedback". */
  notCopied: string;
  pending: boolean;
  error: string | null;
  onCopy: (name: string, description: string) => void;
  onClose: () => void;
};

/** Name and describe a copy of an agent or application (docs/10-ui.md#copy-dialog). */
export function CopyDialog({
  kind,
  source,
  startsFrom,
  notCopied,
  pending,
  error,
  onCopy,
  onClose,
  ...rest
}: Props) {
  const [name, setName] = useState(`${source}_copy`);
  const [description, setDescription] = useState(rest.description);
  const [touched, setTouched] = useState(false);
  const nameError = touched && !SLUG.test(name) ? 'Lowercase letters, digits and _, e.g. reader' : undefined;
  const submit = (event: FormEvent) => {
    event.preventDefault();
    setTouched(true);
    if (SLUG.test(name)) onCopy(name, description);
  };
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" type="submit" form="copy-form" disabled={pending}>
        Copy {kind}
      </Button>
    </>
  );
  return (
    <Modal title={`Copy ${source}`} onClose={onClose} footer={footer}>
      <form id="copy-form" onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field label="New name" htmlFor="copy-name" error={nameError}>
          <input
            id="copy-name"
            className={`${INPUT_CLASS} font-mono`}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </Field>
        <Field label="Description" htmlFor="copy-description">
          <textarea
            id="copy-description"
            rows={3}
            maxLength={500}
            className={INPUT_CLASS}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </Field>
        <p className="text-sm text-ink-2">
          The copy&apos;s draft starts from {source}&apos;s {startsFrom}. Not copied: {notCopied}.
        </p>
        {error && <p className="text-sm text-danger">{error}</p>}
        <p className="text-xs text-muted">Nothing goes live until the copy publishes a version.</p>
      </form>
    </Modal>
  );
}
