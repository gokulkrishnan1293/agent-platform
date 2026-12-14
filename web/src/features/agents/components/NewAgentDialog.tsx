import { type FormEvent, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { Button, Field, INPUT_CLASS, Modal } from '../../../ui';
import { useCreateAgent } from '../hooks/useAgents';

const SLUG = /^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$/;

/** Name and describe a new agent; it starts as an empty draft and opens in the builder. */
export function NewAgentDialog({ onClose }: { onClose: () => void }) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [touched, setTouched] = useState(false);
  const create = useCreateAgent();
  const navigate = useNavigate();
  const nameError = touched && !SLUG.test(name) ? 'Lowercase letters, digits and _, e.g. reader' : undefined;

  const submit = (event: FormEvent) => {
    event.preventDefault();
    setTouched(true);
    if (!SLUG.test(name)) return;
    create.mutate({ name, description }, { onSuccess: (agent) => navigate(`/agents/${agent.name}`) });
  };
  const footer = (
    <>
      <Button onClick={onClose}>Cancel</Button>
      <Button variant="primary" type="submit" form="new-agent" disabled={create.isPending}>
        Create draft
      </Button>
    </>
  );
  return (
    <Modal title="New agent" onClose={onClose} footer={footer}>
      <form id="new-agent" onSubmit={submit} noValidate className="flex flex-col gap-4">
        <Field label="Name" htmlFor="agent-name" error={nameError}>
          <input
            id="agent-name"
            className={`${INPUT_CLASS} font-mono`}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </Field>
        <Field label="Description" htmlFor="agent-description" hint="One or two sentences.">
          <textarea
            id="agent-description"
            rows={3}
            maxLength={500}
            className={INPUT_CLASS}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </Field>
        {create.isError && <p className="text-sm text-danger">{create.error.message}</p>}
        <p className="text-xs text-muted">Nothing goes live until a version is published.</p>
      </form>
    </Modal>
  );
}
