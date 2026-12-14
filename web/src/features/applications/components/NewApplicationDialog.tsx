import { type FormEvent, useState } from 'react';

import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { useApplicationChange } from '../hooks/useApplications';

const SLUG = /^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$/;

/** Name and describe a consumer of agents; agents are linked to it afterwards. */
export function NewApplicationDialog({
  onClose,
  onCreated,
}: {
  onClose: () => void;
  onCreated: (name: string) => void;
}) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [touched, setTouched] = useState(false);
  const { create } = useApplicationChange();
  const nameError = touched && !SLUG.test(name) ? 'Lowercase letters, digits and _, e.g. appeals' : undefined;
  const submit = (event: FormEvent) => {
    event.preventDefault();
    setTouched(true);
    if (!SLUG.test(name)) return;
    create.mutate(
      { name, description: description || undefined },
      { onSuccess: (app) => onCreated(app.name) },
    );
  };
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" type="submit" form="new-application" disabled={create.isPending}>
        Create application
      </Button>
    </>
  );
  return (
    <Modal title="New application" onClose={onClose} footer={footer}>
      <form id="new-application" onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field label="Name" htmlFor="application-name" error={nameError}>
          <input
            id="application-name"
            className={`${INPUT_CLASS} font-mono`}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </Field>
        <Field
          label="Objective"
          htmlFor="application-description"
          hint="What the consuming system uses its agents for."
        >
          <textarea
            id="application-description"
            rows={3}
            maxLength={2000}
            className={INPUT_CLASS}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </Field>
        {create.isError && <p className="text-sm text-danger">{create.error.message}</p>}
      </form>
    </Modal>
  );
}
