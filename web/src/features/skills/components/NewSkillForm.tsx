import { type FormEvent, useState } from 'react';

import { Button, Field, INPUT_CLASS } from '../../../ui';
import { useCreateSkill } from '../hooks/useSkills';

const SLUG = /^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$/;

/** Create a skill; its first draft starts empty and is written in the editor. */
export function NewSkillForm({ onCreated }: { onCreated: (name: string) => void }) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const create = useCreateSkill();
  const invalid = name !== '' && !SLUG.test(name);
  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (!SLUG.test(name)) return;
    create.mutate({ name, description, body: '' }, { onSuccess: () => onCreated(name) });
  };
  return (
    <form onSubmit={submit} className="flex flex-col gap-2 rounded-lg border border-line-2 p-3">
      <Field
        label="New skill"
        htmlFor="skill-name"
        error={invalid ? 'Dotted slug, e.g. reader.extract' : undefined}
      >
        <input
          id="skill-name"
          placeholder="reader.extract"
          className={`${INPUT_CLASS} font-mono`}
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
      </Field>
      <input
        aria-label="Skill description"
        placeholder="Description"
        className={INPUT_CLASS}
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <Button type="submit" disabled={!name || invalid || create.isPending}>
        Create skill
      </Button>
      {create.isError && <p className="text-xs text-danger">{create.error.message}</p>}
    </form>
  );
}
